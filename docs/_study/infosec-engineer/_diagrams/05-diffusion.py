"""CH5 1절 확산: 16비트 블록에서 바뀐 한 비트의 영향이 두 라운드 만에 전체에 닿는다 (light/dark PNG)."""
from _common import diagram, plt

W, YMAX = 11.6, 50
LEFT, GROUP, BIT = 21.5, 21.2, 4.4           # 첫 묶음의 가운데, 묶음 사이, 비트 사이
CELL_IN, BOX1, BOX2, CELL_OUT = 46.4, 36, 14.5, 3.6
HOT = (1, 2)                                 # 바뀐 비트: 둘째 묶음의 셋째 자리


def x_of(group, bit):
    return LEFT + GROUP * group + BIT * (bit - 1.5)


def draw(d):
    P, ax = d.P, d.ax

    def line(x1, y1, x2, y2, hot):
        ax.plot([x1, x2], [y1, y2], color=P["accent"] if hot else P["edge"], lw=2.2 if hot else 1.0,
                alpha=1 if hot else 0.55, zorder=4 if hot else 2, solid_capstyle="round")

    def cells(y, hot):
        for g in range(4):
            for b in range(4):
                on = hot(g, b)
                ax.add_patch(plt.Rectangle((x_of(g, b) - 1.7, y - 1.9), 3.4, 3.8, facecolor=P["accent"] if on else P["chip"],
                                           edgecolor=P["accent"] if on else P["edge"], lw=1.2, zorder=5))

    def boxes(y, hot):
        for g in range(4):
            d.box(x_of(g, 0) - 2.2, y - 3.1, BIT * 3 + 4.4, 6.2, P["purple"], ec=P["accent"] if hot(g) else None,
                  lw=2.4 if hot(g) else 1.4)
            d.text(x_of(g, 1.5), y, "치환", size=11)

    cells(CELL_IN, lambda g, b: (g, b) == HOT)
    boxes(BOX1, lambda g: g == HOT[0])
    boxes(BOX2, lambda g: True)
    cells(CELL_OUT, lambda g, b: True)
    for g in range(4):
        for b in range(4):
            x = x_of(g, b)
            line(x, CELL_IN - 1.9, x, BOX1 + 3.2, (g, b) == HOT)
            # 전치: g번 상자의 b번 비트는 b번 상자의 g번 자리로 간다
            line(x, BOX1 - 3.2, x_of(b, g), BOX2 + 3.2, g == HOT[0])
            line(x, BOX2 - 3.2, x, CELL_OUT + 2, True)
    for y, s in ((CELL_IN, "블록 16비트"), (BOX1, "1라운드"), ((BOX1 + BOX2) / 2, "전치"), (BOX2, "2라운드"), (CELL_OUT, "결과")):
        d.text(11, y, s, size=10.5, color=P["dim"], ha="right")


diagram("05-diffusion", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
