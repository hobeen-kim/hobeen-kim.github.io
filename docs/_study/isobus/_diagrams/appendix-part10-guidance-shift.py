"""부록 Part 10 D.31: 안내 패턴을 옮기는 것(C, D)과 밀어내는 것(E)의 차이 (light/dark PNG)."""
import math

from _common import diagram

PW, PH = 41.4, 27.6


def panel(d, x, y, note):
    d.box(x, y, PW, PH, d.P["chip"], lw=1.0, r=0.02)
    d.text(x + PW / 2, y + PH - 2.4, note, size=10.2, color=d.P["dim"])


def old(d, pts):
    d.ax.plot([p[0] for p in pts], [p[1] for p in pts], color=d.P["dim"], lw=2.0, ls=(0, (5, 3)), zorder=3)


def new(d, pts):
    d.ax.plot([p[0] for p in pts], [p[1] for p in pts], color=d.P["accent"], lw=3.0, zorder=4,
              solid_capstyle="round")


def dot(d, x, y, color):
    d.ax.plot([x], [y], "o", ms=8, color=color, zorder=6)


def curve(x0, y0, h, n=80):
    """아래에서 위로 가면서 오른쪽으로 불룩한 선."""
    return [(x0 + 3.4 * math.sin(math.pi * t / n), y0 + h * t / n) for t in range(n + 1)]


def push(pts, dist):
    """선을 자기 방향에 수직으로 dist만큼(오른쪽이 양수) 밀어낸다."""
    out = []
    for i, (x, y) in enumerate(pts):
        (xa, ya), (xb, yb) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        tx, ty = xb - xa, yb - ya
        size = math.hypot(tx, ty)
        out.append((x + dist * ty / size, y - dist * tx / size))
    return out


def circle(cx, cy, r):
    return [(cx + r * math.cos(t / 40 * math.pi), cy + r * math.sin(t / 40 * math.pi)) for t in range(81)]


def draw(d):
    P = d.P
    dim, acc, org = P["dim"], P["accent"], P["orange"]
    left, right, top, bottom = 14.4, 57.6, 31.4, 1.4
    d.text(7.2, top + PH / 2, "옮기기\n(C, D)", size=12.5, weight="bold", color=acc)
    d.text(7.2, bottom + PH / 2, "밀어내기\n(E)", size=12.5, weight="bold", color=acc)

    # 옮기기: 곡선. 모양은 그대로이고 자리만 바뀐다
    panel(d, left, top, "모양은 그대로, 자리만 바뀐다")
    ax, ay, dx, dy = left + 11.0, top + 3.4, 16.0, 4.6
    line = curve(ax, ay, 13.0)
    old(d, line)
    new(d, [(x + dx, y + dy) for x, y in line])
    dot(d, ax, ay, dim)
    dot(d, ax + dx, ay + dy, acc)
    d.text(ax - 2.0, ay, "A", size=11, weight="bold")
    d.text(ax + dx - 2.0, ay + dy, "A", size=11, weight="bold")
    d.arrow(ax + 0.6, ay, ax + dx, ay, color=org, lw=1.8)
    d.arrow(ax + dx, ay, ax + dx, ay + dy - 0.5, color=org, lw=1.8)
    d.text(ax + dx / 2 + 1.0, ay + 1.5, "동쪽 (C)", size=9.6, color=org)
    d.text(ax + dx + 1.0, ay + dy / 2 - 0.2, "북쪽 (D)", size=9.6, color=org, ha="left")

    # 옮기기: 피벗. 중심이 함께 옮겨 간다
    panel(d, right, top, "중심이 함께 옮겨 간다")
    cx, cy, r, dx, dy = right + 11.5, top + 9.4, 6.4, 15.5, 4.2
    old(d, circle(cx, cy, r))
    new(d, circle(cx + dx, cy + dy, r))
    dot(d, cx, cy, dim)
    dot(d, cx + dx, cy + dy, acc)
    d.arrow(cx + 0.6, cy, cx + dx, cy, color=org, lw=1.8)
    d.arrow(cx + dx, cy, cx + dx, cy + dy - 0.5, color=org, lw=1.8)
    d.text(cx - 0.2, cy + 1.8, "중심", size=10, weight="bold")
    d.text(cx + dx, cy + dy + 1.8, "중심", size=10, weight="bold")

    # 밀어내기: 곡선. 어디서나 같은 거리만큼 떨어지도록 다시 만든다
    panel(d, left, bottom, "어디서나 같은 거리만큼 떨어진 선을 새로 만든다")
    ax, ay, dist = left + 16.0, bottom + 5.4, 5.6
    line = curve(ax, ay, 13.0)
    moved = push(line, dist)
    old(d, line)
    new(d, moved)
    for i in (6, 28, 52, 74):
        d.arrow(*line[i], *moved[i], color=org, lw=1.6)
    dot(d, *line[0], dim)
    d.text(ax - 2.0, ay, "A", size=11, weight="bold")

    # 밀어내기: 피벗. 중심은 그대로이고 반지름이 바뀐다
    panel(d, right, bottom, "중심은 그대로, 반지름이 바뀐다")
    cx, cy, r, dist = right + PW / 2, bottom + 11.6, 6.0, 4.2
    old(d, circle(cx, cy, r))
    new(d, circle(cx, cy, r + dist))
    dot(d, cx, cy, acc)
    d.text(cx, cy + 1.9, "중심", size=10, weight="bold")
    for deg in (-25, 25, 155, 205):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        d.arrow(cx + r * c, cy + r * s, cx + (r + dist) * c, cy + (r + dist) * s, color=org, lw=1.6)


diagram("appendix-part10-guidance-shift", draw, w=12, h=7.2, xmax=100, ymax=60)
