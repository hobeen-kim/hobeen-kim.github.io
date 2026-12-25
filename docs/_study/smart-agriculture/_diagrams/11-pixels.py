"""11장 2절: 100 m x 40 m 논 한 필지 위에 놓인 10 m 화소. 온전히 안에 드는 것만 칠한다.

논의 방향은 위성의 칸과 나란하지 않으므로 17도 돌려 놓았다. 이 자리에서는 24칸이 온전히 들어간다.
방향과 자리를 바꿔 가며 2,000번 세면 평균 24칸, 가장 적을 때 18칸, 가장 많을 때 27칸이다.
"""
import numpy as np

from _common import diagram, plt

L, W, PX, TURN = 100, 40, 10, np.radians(17)
OX, OY = 2.0, 5.0                               # 칸이 놓인 자리 [m]


def local(x, y):
    """위성의 칸 좌표를 논의 긴 쪽과 짧은 쪽 좌표로 바꾼다."""
    return x * np.cos(TURN) + y * np.sin(TURN), -x * np.sin(TURN) + y * np.cos(TURN)


def cells():
    full, part = [], []
    for i in range(-8, 9):
        for j in range(-6, 7):
            x0, y0 = i * PX + OX, j * PX + OY
            t = np.linspace(0, PX, 21)
            gx, gy = np.meshgrid(x0 + t, y0 + t)
            u, v = local(gx, gy)
            inside = (abs(u) <= L / 2 + 1e-9) & (abs(v) <= W / 2 + 1e-9)
            if inside.all(): full.append((x0, y0))
            elif inside.any(): part.append((x0, y0))
    return full, part


def draw(d):
    P, ax = d.P, d.ax
    full, part = cells()
    print("온전히 안", len(full), "걸친 칸", len(part))
    ax.set_aspect("equal")
    for i in range(-8, 9):
        ax.plot([i * PX + OX] * 2, [-46 + OY, 44 + OY], color=P["edge"], lw=0.6, alpha=0.45, zorder=1)
    for j in range(-5, 5):
        ax.plot([-80 + OX, 80 + OX], [j * PX + OY] * 2, color=P["edge"], lw=0.6, alpha=0.45, zorder=1)
    for x, y in part:
        ax.add_patch(plt.Rectangle((x, y), PX, PX, facecolor=P["brown"], edgecolor=P["edge"], lw=1.0, zorder=2))
    for x, y in full:
        ax.add_patch(plt.Rectangle((x, y), PX, PX, facecolor=P["green"], edgecolor=P["edge"], lw=1.0, zorder=3))
    corner = [(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)]
    pts = [(u * np.cos(TURN) - v * np.sin(TURN), u * np.sin(TURN) + v * np.cos(TURN)) for u, v in corner]
    ax.add_patch(plt.Polygon(pts, closed=True, fill=False, edgecolor=P["accent"], lw=2.6, zorder=5))
    (ax0, ay0), (ax1, ay1), (ax2, ay2) = pts[0], pts[1], pts[2]
    ax.text((ax0 + ax1) / 2 + 3.2, (ay0 + ay1) / 2 - 11.5, "100 m", color=P["accent"], fontsize=12, ha="center", va="center", rotation=17, zorder=6)
    ax.text((ax1 + ax2) / 2 + 9.5, (ay1 + ay2) / 2 + 2.5, "40 m", color=P["accent"], fontsize=12, ha="center", va="center", zorder=6)
    ax.text(83, 33, "한 칸은\n10 m × 10 m", color=P["dim"], fontsize=11, ha="left", va="center", linespacing=1.4)
    for y, color, label in ((-16, "green", "온전히 이 논\n24칸"), (-33, "brown", "논둑과 옆 논이\n섞인 칸")):
        ax.add_patch(plt.Rectangle((84, y - 4), 8, 8, facecolor=P[color], edgecolor=P["edge"], lw=1.0))
        ax.text(95, y, label, color=P["text"], fontsize=11, ha="left", va="center", linespacing=1.4)
    ax.set_xlim(-80, 122)
    ax.set_ylim(-44, 48)


diagram("11-pixels", draw, w=10.6, h=4.85)
