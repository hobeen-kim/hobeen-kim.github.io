"""부록 Part 7: 히치 roll, pitch, yaw의 0도 기준과 양수 방향 (light/dark PNG)."""
import math

from matplotlib.patches import Circle, Polygon

from _common import diagram


def turn(cx, cy, x, y, deg):
    """중심 (cx, cy)에서 (x, y)만큼 떨어진 점을 deg만큼 돌린다(반시계가 양수)."""
    a = math.radians(deg)
    return cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)


def bar(d, cx, cy, w, h, deg):
    P = d.P
    corners = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    d.ax.add_patch(Polygon([turn(cx, cy, x, y, 0) for x, y in corners], closed=True, facecolor="none",
                           edgecolor=P["dim"], lw=1.3, ls=(0, (4, 3)), zorder=3))
    d.ax.add_patch(Polygon([turn(cx, cy, x, y, deg) for x, y in corners], closed=True, facecolor=P["green"],
                           edgecolor=P["edge"], lw=1.6, zorder=4))


def sweep(d, cx, cy, r, start, end):
    """start도에서 end도까지 도는 화살표. end가 크면 반시계 방향이다."""
    n = 40
    pts = [turn(cx, cy, r, 0, start + (end - start) * i / n) for i in range(n + 1)]
    d.ax.plot([p[0] for p in pts[:-3]], [p[1] for p in pts[:-3]], color=d.P["orange"], lw=2.4, zorder=6)
    d.arrow(*pts[-5], *pts[-1], color=d.P["orange"], lw=2.4)


def plus(d, x, y):
    d.text(x, y, "+", size=17, weight="bold", color=d.P["orange"])


def draw(d):
    P = d.P
    for x in (1, 34.3, 67.6):
        d.box(x, 1.2, 31.4, 36.4, P["chip"], lw=1.0, r=0.02)

    # roll: 주행 방향을 보고 선 모습. 시계 방향이 양수
    cx, cy = 16.7, 10.5
    d.text(cx, 34.6, "roll", size=12.5, weight="bold", color=P["accent"])
    d.text(cx, 31.6, "주행 방향을 보고 섰을 때", size=9.4, color=P["dim"])
    for wx in (cx - 9.5, cx + 9.5):
        d.box(wx - 1.6, 18.6, 3.2, 8.4, P["gray"], lw=1.1, r=0.01)
    d.ax.plot([cx - 7.9, cx + 7.9], [22.8, 22.8], color=P["edge"], lw=2.2, zorder=2)
    d.text(cx, 24.6, "뒤 차축", size=9)
    bar(d, cx, cy, 18, 2.4, -14)
    d.text(*turn(cx, cy, 0, 0, 0), "히치", size=8.8)
    sweep(d, cx, cy, 11.6, 6, -18)
    plus(d, cx + 13, cy - 4.4)

    # pitch: 트랙터 왼쪽에서 본 모습. 앞쪽이 왼쪽, 반시계 방향이 양수
    cx, cy, lean = 53, 13.2, 14
    d.text(50, 34.6, "pitch", size=12.5, weight="bold", color=P["accent"])
    d.text(50, 31.6, "왼쪽에서 볼 때", size=9.4, color=P["dim"])
    d.box(37, 6.8, 8.6, 12.4, P["blue"], lw=1.2, r=0.02)
    d.text(41.3, 13, "트랙터\n뒤쪽", size=9)
    d.arrow(44.8, 23.4, 37.4, 23.4, color=P["violet"], lw=1.5)
    d.text(41.1, 25.4, "앞", size=9, color=P["violet"])
    for y, from_y in ((6.2, 16.2), (-6.2, 9.4)):
        px, py = turn(cx, cy, 0, y, lean)
        d.ax.plot([45.7, px], [from_y, py], color=P["edge"], lw=1.8, zorder=2)
    bar(d, cx, cy, 2.4, 15, lean)
    for y in (6.2, -6.2):
        d.ax.add_patch(Circle(turn(cx, cy, 0, y, lean), 0.75, facecolor=P["bg"], edgecolor=P["edge"], lw=1.3,
                              zorder=5))
    sweep(d, cx, cy, 10.6, 78, 112)
    plus(d, cx - 6.4, cy + 10.6)

    # yaw: 위에서 본 모습. 앞쪽이 위, 반시계 방향이 양수
    cx, cy = 83.3, 7.4
    d.text(cx, 34.6, "yaw", size=12.5, weight="bold", color=P["accent"])
    d.text(cx, 31.6, "위에서 볼 때", size=9.4, color=P["dim"])
    d.box(cx - 5, 13.6, 10, 13.6, P["blue"], lw=1.2, r=0.02)
    d.text(cx, 20.4, "트랙터", size=9)
    d.arrow(cx + 9.6, 17.6, cx + 9.6, 25.6, color=P["violet"], lw=1.5)
    d.text(cx + 11.7, 21.6, "앞", size=9, color=P["violet"])
    d.ax.plot([cx, cx], [cy, 13.6], color=P["edge"], lw=2.0, zorder=2)
    bar(d, cx, cy, 17, 2.4, 14)
    d.text(cx, cy, "히치", size=8.8)
    sweep(d, cx, cy, 11.2, -6, 19)
    plus(d, cx + 13, cy + 4.2)


diagram("appendix-part07-hitch-angles", draw, w=12, h=4.7, xmax=100, ymax=38.8)
