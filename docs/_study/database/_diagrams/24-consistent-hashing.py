"""24장: Consistent Hashing 링. 샤드 E를 더하면 A와 E 사이 구간의 키만 옮긴다. 가상 노드."""
import math

from matplotlib.patches import Wedge, Circle

from _common import diagram

R, WD = 11.0, 2.8          # 링 바깥 반지름, 링 두께
CY = 17.5                  # 링 중심 y


def pos(cx, theta, r):
    """theta: 12시 방향에서 시계 방향으로 잰 각도(도)."""
    a = math.radians(90 - theta)
    return cx + r * math.cos(a), CY + r * math.sin(a)


def ring(d, cx, points, colors, highlight=None):
    """points: [(이름, 각도)], 각 점은 시계 반대 방향 바로 앞 점부터 자기까지를 맡는다."""
    P = d.P
    pts = sorted(points, key=lambda p: p[1])
    for i, (name, th) in enumerate(pts):
        prev = pts[i - 1][1] - (360 if i == 0 else 0)
        fc = colors[name[0]]
        hl = highlight is not None and name == highlight
        d.ax.add_patch(Wedge((cx, CY), R, 90 - th, 90 - prev, width=WD, facecolor=fc,
                             edgecolor=P["orange"] if hl else P["edge"],
                             lw=2.6 if hl else 1.0, zorder=2 if not hl else 3))
    for name, th in pts:
        x, y = pos(cx, th, R - WD / 2)
        d.ax.add_patch(Circle((x, y), 1.55, facecolor=P["bg"], edgecolor=P["text"],
                              lw=1.4, zorder=5))
        d.text(x, y, name, size=9.5 if len(name) == 1 else 8.0)


def keys(d, cx, angles, moved=()):
    P = d.P
    for th in angles:
        x, y = pos(cx, th, R - WD / 2)
        c = P["orange"] if th in moved else P["text"]
        d.ax.add_patch(Circle((x, y), 0.45, facecolor=c, edgecolor="none", zorder=6))


def draw(d):
    P = d.P
    colors = {"A": P["blue"], "B": P["green"], "C": P["brown"], "D": P["purple"], "E": P["gray"]}
    key_angles = [8, 47, 61, 98, 158, 186, 252, 278, 334]
    base = [("A", 30), ("B", 120), ("C", 210), ("D", 300)]

    # 1. 샤드 4개
    c1 = 17
    d.text(c1, 33.5, "샤드 4개", size=11, weight="bold")
    ring(d, c1, base, colors)
    keys(d, c1, key_angles)
    d.text(c1, CY, "키는 시계 방향으로\n처음 만나는 샤드에", size=8.8, color=P["dim"])

    # 2. 샤드 E 추가
    c2 = 50
    d.text(c2, 33.5, "샤드 E 추가", size=11, weight="bold")
    ring(d, c2, base + [("E", 75)], colors, highlight="E")
    keys(d, c2, key_angles, moved=(47, 61))
    d.text(c2, CY, "A와 E 사이의\n키만 E로 이동", size=8.8, color=P["orange"])

    # 3. 가상 노드
    c3 = 83
    d.text(c3, 33.5, "가상 노드 (샤드마다 점 3개)", size=11, weight="bold")
    vnodes = [("A1", 20), ("B1", 48), ("C1", 80), ("D1", 105), ("A2", 140), ("C2", 165),
              ("B2", 195), ("D2", 225), ("C3", 250), ("A3", 280), ("D3", 310), ("B3", 340)]
    ring(d, c3, vnodes, colors)
    d.text(c3, CY, "짧은 구간과 긴 구간이\n섞여 고르게 나뉜다", size=8.8, color=P["dim"])


diagram("24-consistent-hashing", draw, w=14, h=5.04, ymax=36.0)
