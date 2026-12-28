"""62장 3절: 일관된 해싱의 고리. 본문의 파이썬과 같은 해시로 구한 실제 자리다 (light/dark PNG).

서버와 회원의 자리는 MD5 값을 2의 32제곱으로 나눈 나머지이고, 12시에서 시계 방향으로 커진다.
"""
import hashlib
import math

from matplotlib.patches import Circle, Wedge

from _common import diagram

R, WIDTH, CY = 12.0, 3.0, 15.6
COLORS = {"A": "blue", "B": "green", "C": "brown", "D": "purple", "E": "gray"}
MEMBERS = range(1041, 1047)          # 작은 가게의 회원 여섯
NUDGE = {1042: 4, 1046: -8}         # 이웃한 이름표가 겹치지 않게 조금 돌려 놓는다


def angle(text):
    return int(hashlib.md5(text.encode()).hexdigest(), 16) % 2**32 / 2**32 * 360


def at(cx, deg, r):
    a = math.radians(90 - deg)
    return cx + r * math.cos(a), CY + r * math.sin(a)


def ring(d, cx, title, servers, points, center, members=True, new=None):
    P = d.P
    d.text(cx, 32.2, title, size=11.5)
    pts = sorted((angle(f"{s}-{i}"), s) for s in servers for i in range(points))
    for i, (deg, s) in enumerate(pts):
        prev = pts[i - 1][0] - (360 if i == 0 else 0)
        hot = s == new
        one = points == 1
        d.ax.add_patch(Wedge((cx, CY), R, 90 - deg, 90 - prev, width=WIDTH, facecolor=P[COLORS[s]],
                             edgecolor=(P["accent"] if hot else P["edge"]) if one else "none",
                             lw=2.4 if hot and one else 1.0, zorder=3 if hot else 2))
    if points > 1:
        for r in (R, R - WIDTH):
            d.ax.add_patch(Circle((cx, CY), r, facecolor="none", edgecolor=P["edge"], lw=1.0, zorder=4))
    else:
        for deg, s in pts:
            x, y = at(cx, deg, R - WIDTH / 2)
            d.ax.add_patch(Circle((x, y), 1.55, facecolor=P["bg"], edgecolor=P["accent"] if s == new else P["text"],
                                  lw=2.0 if s == new else 1.4, zorder=6))
            d.text(x, y - 0.05, s, size=10)
            d.ax.texts[-1].set_zorder(7)
    if members:
        for m in MEMBERS:
            deg = angle(str(m))
            x, y = at(cx, deg, R - WIDTH)
            ink = P["accent"] if m == 1044 else P["text"]      # 화살표가 따라가는 회원
            d.ax.add_patch(Circle((x, y), 0.45, facecolor=ink, edgecolor="none", zorder=8))
            lx, ly = at(cx, deg + NUDGE.get(m, 0), R - WIDTH - 2.2)
            d.text(lx, ly, str(m), size=8.5, color=ink)
        walk(d, cx, angle("1044"), next(g for g, _ in pts if g > angle("1044")))
    d.text(cx, CY, center, size=9.5, color=P["dim"])


def walk(d, cx, start, end):
    """고리 바깥을 따라 시계 방향으로 도는 화살표."""
    r, stop = R + 1.0, end - 5
    path = [at(cx, start + (stop - start) * k / 60, r) for k in range(61)]
    d.ax.plot(*zip(*path[:-3]), color=d.P["accent"], lw=1.8, zorder=5)
    d.arrow(*path[-6], *path[-1])


def draw(d):
    ring(d, 17, "서버 넷", "ABCD", 1, "")
    ring(d, 50, "E를 더한 뒤", "ABCDE", 1, "", new="E")
    ring(d, 83, "점을 100개씩 놓으면", "ABCDE", 100, "서버마다\n18~22퍼센트", members=False)


diagram("62-ring", draw, w=10, h=3.45, xmax=100, ymax=34.5)
