"""부록 Part 10 D.30: 안내 패턴 다섯 가지의 기준선, 점, 퍼뜨린 선 (light/dark PNG)."""
import math

from _common import diagram

PW, PH = 31.4, 32.6                       # 칸의 크기
COLS, ROWS = (1, 34.3, 67.6), (35.8, 1.2)  # 칸의 왼쪽 x, 아래쪽 y
GAP = 5.2                                 # 이웃한 선 사이의 간격


def panel(d, col, row, name, note):
    x, y = COLS[col], ROWS[row]
    d.box(x, y, PW, PH, d.P["chip"], lw=1.0, r=0.02)
    d.text(x + PW / 2, y + PH - 2.7, name, size=13, weight="bold", color=d.P["accent"])
    d.text(x + PW / 2, y + PH - 5.6, note, size=9.6, color=d.P["dim"])
    return x + PW / 2, y


def base(d, pts):
    d.ax.plot([p[0] for p in pts], [p[1] for p in pts], color=d.P["accent"], lw=3.0, zorder=4,
              solid_capstyle="round")


def spread(d, pts):
    d.ax.plot([p[0] for p in pts], [p[1] for p in pts], color=d.P["dim"], lw=1.5, ls=(0, (5, 3)), zorder=2)


def dot(d, x, y, label=None, dx=0.0, dy=0.0, small=False):
    d.ax.plot([x], [y], "o", ms=5 if small else 9, color=d.P["accent"], zorder=6)
    if label:
        d.text(x + dx, y + dy, label, size=11.5, weight="bold")


def gap(d, x1, x2, y, label=None):
    d.arrow(x1, y, x2, y, color=d.P["orange"], lw=1.7, style="<|-|>")
    if label:
        d.text((x1 + x2) / 2, y - 1.9, label, size=9.6, color=d.P["orange"])


def curve(cx, y0, h, shift=0.0, n=60):
    """아래에서 위로 가는 굽은 선."""
    return [(cx + shift + 2.4 * math.sin(2 * math.pi * t / n), y0 + h * t / n) for t in range(n + 1)]


def loop(cx, cy, a, b, start, end, n=220):
    """바깥에서 안쪽으로 감기는 둥근 네모 나선. start와 end는 바퀴 수다."""
    pts = []
    for i in range(n + 1):
        turn = start + (end - start) * i / n
        ang = -math.pi / 2 - 2 * math.pi * turn
        c, s = math.cos(ang), math.sin(ang)
        ra, rb = a - GAP * 0.62 * turn, b - GAP * 0.62 * turn
        pts.append((cx + ra * math.copysign(abs(c) ** 0.55, c), cy + rb * math.copysign(abs(s) ** 0.55, s)))
    return pts


def draw(d):
    P = d.P
    low, high = 4.2, 23.4

    # AB: 두 점을 잇는 직선
    cx, y = panel(d, 0, 0, "1  AB", "두 점을 잇는 직선")
    for k in (-2, -1, 1, 2):
        spread(d, [(cx + k * GAP, y + low - 1.4), (cx + k * GAP, y + high + 1.4)])
    base(d, [(cx, y + low), (cx, y + high)])
    dot(d, cx, y + low, "A", dx=-2.0)
    dot(d, cx, y + high, "B", dx=-2.0)
    gap(d, cx, cx + GAP, y + 13.6, "간격")

    # A+: 점 하나와 방위각
    cx, y = panel(d, 1, 0, "2  A+", "점 하나와 방위각")
    for k in (-2, -1, 1, 2):
        spread(d, [(cx + k * GAP, y + low - 1.4), (cx + k * GAP, y + high + 1.4)])
    d.arrow(cx, y + low, cx, y + high + 1.2, color=P["accent"], lw=3.0)
    dot(d, cx, y + low, "A", dx=-2.0)
    gap(d, cx, cx + GAP, y + 13.6, "간격")

    # Curve: 안내점을 따라가는 곡선
    cx, y = panel(d, 2, 0, "3  Curve", "안내점을 따라가는 곡선")
    for k in (-2, -1, 1, 2):
        spread(d, curve(cx, y + low, high - low, k * GAP))
    line = curve(cx, y + low, high - low)
    base(d, line)
    for i in (10, 20, 30, 40, 50):
        dot(d, *line[i], small=True)
    dot(d, *line[0], "A", dx=-2.0)
    dot(d, *line[-1], "B", dx=-2.0)
    gap(d, line[30][0], line[30][0] + GAP, line[30][1])

    # Pivot: 중심을 도는 원
    cx, y = panel(d, 0, 1, "4  Pivot", "중심을 도는 원")
    cy, r = y + 13.2, 7.2
    for rr in (r - GAP * 0.72, r + GAP * 0.72):
        spread(d, [(cx + rr * math.cos(t / 40 * math.pi), cy + rr * math.sin(t / 40 * math.pi)) for t in range(81)])
    base(d, [(cx + r * math.cos(t / 40 * math.pi), cy + r * math.sin(t / 40 * math.pi)) for t in range(81)])
    dot(d, cx, cy, "중심", dy=-2.2)
    d.arrow(cx + 0.7, cy, cx + r - 0.3, cy, color=P["orange"], lw=1.7)
    d.text(cx + (r - GAP * 0.72 + r) / 2, cy - 1.7, "반지름", size=9.2, color=P["orange"])
    for deg, name, dx, dy in ((118, "A", 0.6, 2.2), (152, "B", -2.2, 0.8)):
        px, py = cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))
        d.ax.plot([cx, px], [cy, py], color=P["edge"], lw=1.3, zorder=3)
        dot(d, px, py, name, dx=dx, dy=dy)

    # Spiral: 안으로 감기며 이어지는 선
    cx, y = panel(d, 1, 1, "5  Spiral", "끝이 다음 바퀴로 이어지는 선")
    cy = y + 13.4
    spread(d, loop(cx, cy, 12.6, 10.4, 1.0, 2.6))
    line = loop(cx, cy, 12.6, 10.4, 0.0, 1.0)
    base(d, line)
    for i in range(22, 220, 22):
        dot(d, *line[i], small=True)
    dot(d, *line[0], "A", dx=2.2, dy=-0.2)
    dot(d, *line[-1], "B", dx=0.2, dy=2.0)

    # 범례
    x, y = COLS[2] + 3.4, ROWS[1] + 21.4
    base(d, [(x, y), (x + 6, y)])
    d.text(x + 8, y, "기준선 (LSG에 담는 선)", size=10.4, ha="left")
    spread(d, [(x, y - 4.6), (x + 6, y - 4.6)])
    d.text(x + 8, y - 4.6, "퍼뜨린 선", size=10.4, ha="left")
    dot(d, x + 3, y - 9.2)
    d.text(x + 8, y - 9.2, "A, B, 중심점", size=10.4, ha="left")
    dot(d, x + 3, y - 13.8, small=True)
    d.text(x + 8, y - 13.8, "안내점", size=10.4, ha="left")


diagram("appendix-part10-guidance-patterns", draw, w=12, h=8.4, xmax=100, ymax=70)
