"""38장 5절: 주문 테이블의 페이지를 128개씩 묶고 묶음마다 가장 이른 시각과 늦은 시각만 적는다. 값은 실제 인덱스에서 읽었다."""
from matplotlib.patches import Rectangle

from _common import diagram, table

ROWS = [("…", "…", "…"),
        ("7040", "11-14 07:47", "11-26 17:28"),
        ("7168", "11-26 17:29", "12-08 16:47"),
        ("7296", "12-08 16:48", "12-19 14:12")]
N, COLS, STEP, SIZE = 58, 15, 2.75, 2.15      # 묶음의 수, 한 줄에 놓는 수, 간격, 네모의 크기
HOT = (56, 57)


def spot(i):
    return 52.5 + (i % COLS) * STEP, 17.3 - (i // COLS) * 4.0


def draw(d):
    P, ax = d.P, d.ax
    ys = table(d, 1, 21.0, "BRIN: 묶음 58개", ("첫 페이지", "가장 이른", "가장 늦은"), ROWS, (10, 13, 13), fill="green", dim=(0,))
    ax.add_patch(Rectangle((1, ys[3] - 1.75), 36, 7.0, facecolor="none", edgecolor=P["accent"], linewidth=2.4, zorder=6))
    d.text(52.5, 22.4, "orders: 네모 하나가 페이지 128개", size=10.5, ha="left")
    for i in range(N):
        x, y = spot(i)
        hot = i in HOT
        ax.add_patch(Rectangle((x, y), SIZE, SIZE, facecolor=P["accent"] if hot else P["blue"],
                               edgecolor=P["edge"], lw=0.8, zorder=3))
    x, y = spot(HOT[0])
    d.path([(37.6, ys[2] - 1.75), (45.0, ys[2] - 1.75), (45.0, 2.6), (x + 2.6, 2.6), (x + 2.6, y - 0.3)], lw=2.4)


diagram("38-brin", draw, w=9.6, h=2.55, xmax=96, ymax=25.5)
