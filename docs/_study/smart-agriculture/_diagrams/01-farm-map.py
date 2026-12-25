"""1장 1절: 민지네 농장. 좌표의 한 칸이 1 m다. 뒤의 장이 다시 쓸 수 있게 자리를 여기서 정한다."""
from _common import diagram, plt

W, H = 11, 6.1                       # 그림 크기 [인치]
XMAX = 462                           # 가로 [m]
YMAX = XMAX * H / W                  # 가로와 세로의 비율을 같게 한다

PLOT_W, PLOT_L, LANE = 40, 100, 7    # 논 한 필지의 폭과 길이, 가운데 농로의 폭
PADDY = (24, 18)                     # 앞들 논의 왼쪽 아래
BEAN = (284, 124, 150, 100)          # 언덕 밭. 짧은 쪽(100 m)을 따라 낮아진다
HOUSES = [(284, y, 80, 8) for y in (30, 46, 62)]


def draw(d):
    P, ax = d.P, d.ax

    def rect(x, y, w, h, color, z=2, ec="edge", lw=1.2):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=P[color], edgecolor=P[ec] if ec else "none", lw=lw, zorder=z))

    def measure(p, q, label, at, rotation=0):
        ax.annotate("", p, q, arrowprops=dict(arrowstyle="<->", color=P["dim"], lw=1.2, shrinkA=0, shrinkB=0))
        ax.text(*at, label, fontsize=10, color=P["dim"], rotation=rotation, ha="center", va="center")

    # 길: 마을 길과 논 가운데의 농로
    px, py = PADDY
    lane = py + PLOT_L
    rect(px, lane, 252 - px, LANE, "gray", z=1, ec=None)
    rect(240, 0, 14, YMAX, "gray", z=1, ec=None)

    # 앞들 논: 농로를 사이에 두고 다섯 필지씩. 물꼬는 농로 쪽에 있다
    for y, gate in ((py, lane - 6), (lane + LANE, lane + LANE)):
        for i in range(5):
            x = px + i * PLOT_W
            rect(x, y, PLOT_W, PLOT_L, "green")
            rect(x + PLOT_W / 2 - 3, gate, 6, 6, "accent", z=3, ec=None)
    top = lane + LANE + PLOT_L
    d.text(px + 100, top + 13, "앞들 논 4 ha", size=13, weight="bold")
    measure((px - 7, lane + LANE), (px - 7, top), "100 m", (px - 14, top - 50), rotation=90)
    measure((px, py - 7), (px + PLOT_W, py - 7), "40 m", (px + PLOT_W + 15, py - 7))
    d.text(px + 100, top - 42, "벼", size=12)
    d.text(px + 100, py + 44, "벼", size=12)
    d.arrow(px + 143, lane - 27, px + 141, lane - 8, color=P["dim"], lw=1.3)
    d.text(px + 144, lane - 34, "물꼬", size=10.5)

    # 언덕 밭
    bx, by, bw, bh = BEAN
    rect(bx, by, bw, bh, "green")
    d.text(bx + bw / 2, by + bh + 13, "언덕 밭 1.5 ha", size=13, weight="bold")
    d.text(bx + 48, by + bh / 2, "콩", size=12)
    d.arrow(bx + 88, by + 76, bx + 88, by + 24, color=P["dim"], lw=1.4)
    d.text(bx + 94, by + bh / 2, "조금\n낮아진다", size=10, ha="left")
    measure((bx, by - 7), (bx + bw, by - 7), "150 m", (bx + bw / 2, by - 15))
    measure((bx + bw + 7, by), (bx + bw + 7, by + bh), "100 m", (bx + bw + 14, by + bh / 2), rotation=90)

    # 딸기 온실 세 동. 세로줄은 비닐을 받치는 뼈대다
    for x, y, w, h in HOUSES:
        rect(x, y, w, h, "blue", ec="accent", lw=1.4)
        for k in range(1, 10):
            ax.plot([x + k * w / 10] * 2, [y, y + h], color=P["accent"], lw=0.7, alpha=0.6, zorder=3)
    d.text(HOUSES[0][0] + 40, 84, "딸기 온실 세 동", size=13, weight="bold")
    measure((284, 23), (364, 23), "80 m", (324, 15))
    d.text(369, 66, "폭 8 m", size=10, color=P["dim"], ha="left")

    # 집과 창고
    rect(402, 44, 18, 14, "gray")
    d.text(411, 67, "집", size=11)
    rect(428, 44, 22, 14, "brown")
    d.text(439, 67, "창고", size=11)
    d.text(428, 32, "트랙터, 로터리, 이앙기", size=9.5, color=P["dim"])


diagram("01-farm-map", draw, w=W, h=H, xmax=XMAX, ymax=YMAX)
