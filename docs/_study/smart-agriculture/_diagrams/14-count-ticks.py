"""14장 2절: 위성마다 땅에 깔리는 반송파의 눈금(19 cm)과, 모든 눈금이 함께 맞아떨어지는 자리.

위성의 방위와 앙각은 2026년 12월 24일 오후 3시, 북위 36도 동경 127.5도의 GPS 위성 여섯이다(궤도는 CelesTrak).
높이와 시계는 이미 안다고 치고 납작하게 그렸다. 코드로 좁힌 반지름 1 m 안에서, 눈금마다 2 cm 안으로 맞는 자리를 센다.
"""
from collections import deque

import numpy as np

from _common import diagram, plt

WAVE = 0.1903                                        # GPS L1 반송파의 파장(m)
SATS = [(73.6, 45.3), (310.5, 38.6), (177.4, 35.2), (251.7, 19.5), (37.1, 58.4), (101.9, 15.1)]   # 방위, 앙각
STEP, TOL = 0.005, 0.02


def slope(sat):
    az, el = np.radians(sat)
    return np.cos(el) * np.sin(az), np.cos(el) * np.cos(az)


def candidates(sats):
    g = np.arange(-1.15, 1.15 + STEP / 2, STEP)      # 가장자리에서 한 곳이 둘로 쪼개지지 않게 조금 넓게 찾는다
    e, n = np.meshgrid(g, g)
    ok = np.ones_like(e, bool)
    for sat in sats:
        a, b = slope(sat)
        x = (a * e + b * n) / WAVE
        ok &= np.abs(x - np.round(x)) * WAVE <= TOL
    seen, out = np.zeros_like(ok), []
    for i, j in zip(*np.nonzero(ok)):                # 붙어 있는 칸을 한 곳으로 센다
        if seen[i, j]:
            continue
        queue, part = deque([(i, j)]), []
        seen[i, j] = True
        while queue:
            p, q = queue.popleft()
            part.append((g[q], g[p]))
            for u, v in ((p + 1, q), (p - 1, q), (p, q + 1), (p, q - 1)):
                if 0 <= u < len(g) and 0 <= v < len(g) and ok[u, v] and not seen[u, v]:
                    seen[u, v] = True
                    queue.append((u, v))
        out.append(np.mean(part, axis=0))
    return [c for c in out if np.hypot(*c) <= 1]


def draw(d):
    P = d.P
    for k, many in enumerate((2, 4, 6)):
        ax = d.fig.add_axes([0.015 + 0.33 * k, 0.03, 0.31, 0.83])
        ax.set_aspect("equal")
        ax.set_xlim(-1.08, 1.08)
        ax.set_ylim(-1.08, 1.08)
        ax.axis("off")
        disk = plt.Circle((0, 0), 1, facecolor=P["chip"], edgecolor=P["edge"], lw=1.5, zorder=1)
        ax.add_patch(disk)
        for sat in SATS[:many]:
            a, b = slope(sat)
            size = np.hypot(a, b)
            for tick in range(-6, 7):
                away = tick * WAVE / size
                x0, y0, tx, ty = away * a / size, away * b / size, -b / size, a / size
                line, = ax.plot([x0 - 2 * tx, x0 + 2 * tx], [y0 - 2 * ty, y0 + 2 * ty], color=P["edge"], lw=0.9, alpha=0.75, zorder=2)
                line.set_clip_path(disk)
        spots = candidates(SATS[:many])
        ax.scatter(*np.array(spots).T, s=62 if len(spots) > 1 else 120, color=P["orange" if len(spots) > 1 else "accent"], zorder=4)
        d.text(17 + 33 * k, 46.6, f"위성 {'둘' if many == 2 else '넷' if many == 4 else '여섯'}: 후보 {len(spots)}곳", size=13, weight="bold")
        print(f"위성 {many}기, 후보 {len(spots)}곳")


diagram("14-count-ticks", draw, w=11.4, h=4.5)
