"""13장 2절: 종류만으로 세운 줄이 쪽마다 달라서, 고추 모종은 두 번 나오고 토마토 모종은 빠지는 모습 (light/dark PNG).

줄의 순서는 MySQL 8.4에서 잰 것이다. LIMIT 3의 결과가 8, 7, 2번이고, LIMIT 6의 결과가 7, 8, 1, 2, 3, 4번이다.
"""
from matplotlib.patches import Rectangle

from _common import ROW_H, cell, diagram

W = (7, 15)


def line(d, x, y, kind, name, on, ls="-"):
    P = d.P
    fc, color = (P["blue"], None) if on else (P["bg"], P["dim"])
    cell(d, x, y, W[0], kind, fc, color=color, ls=ls)
    cell(d, x + W[0], y, W[1], name, fc, color=color, ls=ls)


def frame(d, x, y, rows, label, color):
    d.ax.add_patch(Rectangle((x - 0.5, y - 0.5), sum(W) + 1, ROW_H * rows + 1, facecolor="none", edgecolor=color, lw=2.4, zorder=6))
    d.text(x + sum(W) + 1.6, y + ROW_H * rows / 2 - 0.1, label, size=10.5, color=color, ha="left")


def mark(d, x, y, label):
    """토마토 모종의 행을 짚는다."""
    P = d.P
    d.arrow(x + sum(W) + 5.6, y + ROW_H / 2, x + sum(W) + 0.5, y + ROW_H / 2, color=P["orange"], lw=1.7)
    d.text(x + sum(W) + 6.4, y + ROW_H / 2 - 0.1, label, size=10, color=P["orange"], ha="left")


def draw(d):
    P = d.P
    top = 23.0
    # 왼쪽: 1쪽을 만들 때
    x = 1
    d.text(x, top + 1.8, "1쪽을 만들 때 세운 줄", size=10.5, ha="left")
    ys = [top - ROW_H * (i + 1) for i in range(5)]
    for y, (kind, name) in zip(ys, [("도구", "물뿌리개"), ("도구", "모종삽"), ("모종", "고추 모종")]):
        line(d, x, y, kind, name, True)
    line(d, x, ys[3] - 0.9, "모종", "토마토 모종", False)
    line(d, x, ys[4] - 0.9, "…", "나머지 넷", False)
    frame(d, x, ys[2], 3, "1쪽: LIMIT 3", P["accent"])
    mark(d, x, ys[3] - 0.9, "셋 안에 못 들었다")

    # 오른쪽: 2쪽을 만들 때
    x = 53
    d.text(x, top + 1.8, "2쪽을 만들 때 세운 줄", size=10.5, ha="left")
    ys = [top - ROW_H * (i + 1) for i in range(6)]
    for y, (kind, name) in zip(ys, [("도구", "모종삽"), ("도구", "물뿌리개"), ("모종", "토마토 모종")]):
        line(d, x, y, kind, name, False)
    for y, (kind, name) in zip(ys[3:], [("모종", "고추 모종"), ("모종", "상추 모종"), ("모종", "딸기 모종")]):
        line(d, x, y - 0.9, kind, name, True)
    frame(d, x, ys[5] - 0.9, 3, "2쪽: LIMIT 3 OFFSET 3", P["accent"])
    mark(d, x, ys[2], "건너뛴 셋에 들었다")


diagram("13-tie-pages", draw, w=10, h=2.65, xmax=100, ymax=26.5)
