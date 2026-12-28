"""34장 4절: 회원 30만 명을 담은 두 트리를 같은 눈금으로 그린다. 이메일 인덱스는 3층, 이진 탐색 트리는 19층이다."""
from _common import diagram, plt
from matplotlib.patches import Circle

STEP = 2.7                       # 한 층의 높이. 두 트리에 똑같이 쓴다
TOP = 52.5


def line(d, x1, y1, x2, y2, color=None, lw=1.0):
    d.ax.plot([x1, x2], [y1, y2], color=color or d.P["edge"], lw=lw, zorder=1)


def draw(d):
    P = d.P
    # 왼쪽: 이메일 인덱스. 페이지 1개, 3개, 761개
    d.text(33, 58, "이메일 인덱스: 3층", size=13)
    y = [TOP - STEP * i for i in range(3)]
    bw = 1.5
    d.ax.add_patch(plt.Rectangle((31.5, y[0] - bw / 2), 3, bw, facecolor=P["accent"], edgecolor="none", zorder=3))
    for i, x in enumerate((11.5, 31.5, 51.5)):
        d.ax.add_patch(plt.Rectangle((x, y[1] - bw / 2), 3, bw, facecolor=P["accent"] if i == 0 else P["edge"],
                                     edgecolor="none", zorder=3))
        line(d, 33, y[0] - bw / 2, x + 1.5, y[1] + bw / 2, color=P["accent"] if i == 0 else None, lw=2.2 if i == 0 else 1.0)
    n = 84
    for i in range(n):
        x = 1.5 + i * 0.75
        d.ax.add_patch(plt.Rectangle((x, y[2] - bw / 2), 0.5, bw, facecolor=P["accent"] if i == 7 else P["edge"],
                                     edgecolor="none", zorder=3))
    line(d, 13, y[1] - bw / 2, 1.5 + 7 * 0.75 + 0.25, y[2] + bw / 2, color=P["accent"], lw=2.2)
    for x0, x1, x2 in ((13, 9.4, 23), (33, 23.8, 48.8), (53, 49.6, 64)):
        for x in (x1, x2):
            line(d, x0, y[1] - bw / 2, x, y[2] + bw / 2)
    d.text(33, y[2] - 4.2, "페이지 1개, 3개, 761개", size=10.5, color=P["dim"])

    d.ax.plot([70, 70], [1.5, 60], color=P["edge"], lw=1.0, ls=(0, (4, 4)))

    # 오른쪽: 이진 탐색 트리에서 맨 아래까지 내려가는 길 하나
    d.text(94, 58, "이진 탐색 트리: 19층", size=13)
    turns = [0, -1, 1, -1, -1, 1, 1, -1, 1, 1, -1, -1, 1, -1, 1, 1, -1, 1, -1]
    x, pts = 94, []
    for i, t in enumerate(turns):
        x += t * 2.6
        pts.append((x, TOP - STEP * i))
    for i, ((x1, y1), (x2, y2)) in enumerate(zip(pts, pts[1:])):
        line(d, x1, y1, x2, y2, color=P["accent"], lw=2.2)
        ox = x1 - (x2 - x1)
        line(d, x1, y1, ox, y2)
        d.ax.add_patch(Circle((ox, y2), 0.55, facecolor=P["edge"], edgecolor="none", zorder=3))
    for i, (px, py) in enumerate(pts):
        d.ax.add_patch(Circle((px, py), 0.85, facecolor=P["accent"], edgecolor="none", zorder=4))
        if i in (0, 2, 9, 18):
            d.text(110, py, f"{i + 1}층", size=9.5, color=P["dim"], ha="left")


diagram("34-height", draw, w=11.5, h=6.0, xmax=118, ymax=61.5)
