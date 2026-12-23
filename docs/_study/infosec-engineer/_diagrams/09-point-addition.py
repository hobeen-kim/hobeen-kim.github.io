"""CH9 4절 타원곡선에서 두 점 더하기: 직선이 곡선과 만나는 셋째 점을 뒤집는다 (light/dark PNG)."""
from math import sqrt

from matplotlib.patches import Circle

from _common import diagram

A, B = -3.0, 4.0                       # y^2 = x^3 + Ax + B
XP, XQ = -1.95, -0.25
W, YMAX = 8.6, 62
X0, X1, Y0, Y1 = -3.1, 3.7, -5.3, 5.3


def curve(x):
    return sqrt(max(x ** 3 + A * x + B, 0))


YP, YQ = curve(XP), curve(XQ)
M = (YQ - YP) / (XQ - XP)
XR = M * M - XP - XQ
YL = YP + M * (XR - XP)                # 직선 위의 셋째 점
assert abs(YL ** 2 - (XR ** 3 + A * XR + B)) < 1e-9


def draw(d):
    P, ax = d.P, d.ax

    def at(x, y):
        return (x - X0) / (X1 - X0) * 100, (y - Y0) / (Y1 - Y0) * YMAX

    left = next(x / 10000 for x in range(-30000, 0) if (x / 10000) ** 3 + A * x / 10000 + B >= 0)
    xs = [left + (2.95 - left) * (i / 400) ** 2 for i in range(401)]
    for sign in (1, -1):
        ax.plot(*zip(*[at(x, sign * curve(x)) for x in xs]), color=P["accent"], lw=2.6, zorder=3)
    ax.plot(*zip(at(-3.0, 0), at(3.6, 0)), color=P["edge"], lw=1.0, zorder=1)
    ax.plot(*zip(at(0, -5.1), at(0, 5.1)), color=P["edge"], lw=1.0, zorder=1)

    ax.plot(*zip(at(-2.75, YP + M * (-2.75 - XP)), at(3.1, YP + M * (3.1 - XP))), color=P["dim"], lw=1.6, zorder=2)
    ax.plot(*zip(at(XR, YL), at(XR, -YL)), color=P["dim"], lw=1.6, ls=(0, (4, 3)), zorder=2)

    def point(x, y, label, dx, dy):
        px, py = at(x, y)
        ax.add_patch(Circle((px, py), 1.25, facecolor=P["text"], edgecolor=P["bg"], lw=1.2, zorder=6))
        d.text(px + dx, py + dy, label, size=14)

    point(XP, YP, "P", -2.6, 3.4)
    point(XQ, YQ, "Q", -0.4, 4.0)
    point(XR, YL, "만나는 셋째 점", -11.5, 3.6)
    point(XR, -YL, "P + Q", -7.2, -0.6)


diagram("09-point-addition", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
