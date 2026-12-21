"""부록 Part 10 F.3.1: 위에서 본 파종기의 부위와 DDOP 요소의 짝 (light/dark PNG)."""
from matplotlib.patches import Circle

from _common import diagram

FERT, SEED, CONN = "blue", "green", "brown"


def line(d, *pts, lw=1.4):
    d.ax.plot([p[0] for p in pts], [p[1] for p in pts], color=d.P["dim"], lw=lw, zorder=1)


def boom(d, y, color, label):
    P = d.P
    d.text(5.4, y + 6.0, label, size=9.6, weight="bold", ha="left")
    for i in range(4):
        d.box(5.4 + i * 10.3, y, 9.9, 4.0, P[color], lw=1.1, r=0.01)
        d.text(5.4 + i * 10.3 + 4.95, y + 2.0, f"SCT {i + 1}", size=9)


def node(d, x, y, w, h, color, text, size=9.6):
    d.box(x, y, w, h, d.P[color], lw=1.2, r=0.02)
    d.text(x + w / 2, y + h / 2, text, size=size)


def draw(d):
    P = d.P
    # 왼쪽: 위에서 본 모습
    d.arrow(7, 39.2, 7, 47.4, color=P["violet"], lw=1.6)
    d.text(8.6, 43.4, "주행 방향", size=9, color=P["violet"], ha="left")
    d.box(20, 39.4, 12, 8.6, P["gray"], lw=1.2, r=0.02)
    d.text(26, 43.7, "트랙터", size=9.6)
    d.box(2.4, 2.0, 47.2, 32.2, "none", ec=P["accent"], lw=1.5, r=0.03)
    d.text(4.6, 31.6, "DET-0 장치 전체", size=9.6, weight="bold", color=P["accent"], ha="left")
    line(d, (26, 39.4), (26, 34.4), lw=2.0)
    d.ax.add_patch(Circle((26, 34.2), 1.35, facecolor=P[CONN], edgecolor=P["edge"], lw=1.4, zorder=4))
    d.text(28.4, 36.6, "CNN 커넥터", size=9.6, weight="bold", ha="left")
    line(d, (18, 23), (18, 14))
    line(d, (38, 23), (38, 6))
    for x, color, text in ((8, FERT, "BIN 1\n비료 통"), (31, SEED, "BIN 2\n씨앗 통")):
        d.box(x, 21.0, 13, 7.0, P[color], lw=1.2, r=0.03)
        d.text(x + 6.5, 24.5, text, size=9.6)
    boom(d, 12.6, FERT, "FUN 1 비료 붐")
    boom(d, 4.0, SEED, "FUN 2 파종 붐")

    # 오른쪽: DDOP의 나무
    node(d, 69.0, 38.4, 14.6, 6.4, "gray", "DET-0\n장치 전체")
    for x, color, text in ((54.0, FERT, "FUN 1\n비료 붐"), (70.4, SEED, "FUN 2\n파종 붐"),
                           (86.8, CONN, "CNN\n커넥터")):
        node(d, x, 22.4, 12.0, 6.4, color, text)
        line(d, (76.3, 38.4), (76.3, 33.6), (x + 5.9, 33.6), (x + 5.9, 28.8))
    for x, color, text in ((53.0, FERT, "SCT\n1~4"), (61.2, FERT, "BIN 1\n비료 통"),
                           (69.4, SEED, "SCT\n1~4"), (77.6, SEED, "BIN 2\n씨앗 통")):
        node(d, x, 6.4, 7.0, 6.4, color, text, size=9)
        parent = 59.9 if x < 69 else 76.3
        line(d, (parent, 22.4), (parent, 17.6), (x + 3.5, 17.6), (x + 3.5, 12.8))


diagram("appendix-part10-planter-elements", draw, w=12, h=6.0, xmax=101, ymax=50.5)
