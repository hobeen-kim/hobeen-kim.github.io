"""7장 1절: 집의 와이파이가 닿는 데와 값을 보내야 하는 자리. 배치와 좌표는 1장의 농장 지도(01-farm-map.py)와 같다."""
from matplotlib.patches import Circle

from _common import diagram, plt

W, H = 11, 5.75                      # 그림 크기 [인치]
XMAX = 462                           # 가로 [m]
YMAX = XMAX * H / W                  # 가로와 세로의 비율을 같게 한다

ROUTER = (411, 51)                   # 집 안의 공유기
WIFI = 45                            # 와이파이가 닿는 거리 [m]
GATES = [(44 + 40 * i, y) for y in (115, 128) for i in range(5)]
SOIL = [(359, 204), (359, 174), (359, 144)]


def draw(d):
    P, ax = d.P, d.ax

    def rect(x, y, w, h, color, z=2, lw=1.2):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=P[color], edgecolor=P["edge"], lw=lw, zorder=z))

    def dist(p, label, at, color, under):
        ax.plot([ROUTER[0], p[0]], [ROUTER[1], p[1]], color=P[color], lw=1.5, ls=(0, (5, 3)), zorder=5)
        ax.text(*at, label, fontsize=11.5, color=P[color], ha="center", va="center", zorder=8,
                bbox=dict(boxstyle="square,pad=0.2", fc=P[under], ec="none"))

    for y in (18, 125):
        for i in range(5):
            rect(24 + 40 * i, y, 40, 100, "green")
    ax.add_patch(plt.Rectangle((24, 118), 228, 7, facecolor=P["gray"], edgecolor="none", zorder=1))
    rect(284, 124, 150, 100, "green")
    for y in (30, 46, 62):
        rect(284, y, 80, 8, "blue")
    rect(402, 44, 18, 14, "gray", z=4)

    ax.add_patch(Circle(ROUTER, WIFI, facecolor=P["accent"], alpha=0.16, edgecolor="none", zorder=3))
    ax.add_patch(Circle(ROUTER, WIFI, facecolor="none", edgecolor=P["accent"], lw=2.0, zorder=6))

    dist(GATES[4], "217 m", (281, 91), "orange", "bg")
    dist(GATES[5], "375 m", (204, 94.4), "orange", "green")
    for x, y in GATES + SOIL:
        ax.add_patch(Circle((x, y), 4.2, facecolor=P["blue"], edgecolor=P["text"], lw=1.6, zorder=7))

    d.text(124, 234, "앞들 논: 물 높이를 잴 열 곳", size=12.5)
    d.text(359, 234, "언덕 밭: 흙의 수분을 잴 세 곳", size=12.5)
    d.text(324, 16, "딸기 온실 세 동", size=12.5)
    d.text(411, 67, "집", size=11.5)
    d.text(411, 84, "와이파이 45 m", size=11.5, color=P["accent"])


diagram("07-farm-reach", draw, w=W, h=H, xmax=XMAX, ymax=YMAX)
