"""67장 1절: 종류, 지역, 분기의 세 축으로 된 큐브와, 한 지역만 자른 슬라이스, 작게 떼어 낸 다이스."""
from matplotlib.patches import Polygon

from _common import diagram

KINDS, REGIONS, QUARTERS = ("모종", "비료", "도구"), ("모름", "강원", "전북", "충남", "경남"), ("3분기", "4분기")
NX, NY, NZ = len(KINDS), len(REGIONS), len(QUARTERS)
SX, SY = 5.4, 4.4        # 앞면 칸의 너비와 높이
OX, OY = 3.4, 2.4        # 깊이(분기) 방향 한 칸의 이동


def pt(x0, y0, i, j, k):
    return (x0 + i * SX + k * OX, y0 + j * SY + k * OY)


def quad(d, pts, hot):
    P = d.P
    d.ax.add_patch(Polygon(pts, closed=True, facecolor=P["blue"], edgecolor=P["edge"], lw=1.0, zorder=2))
    if hot:
        d.ax.add_patch(Polygon(pts, closed=True, facecolor=P["accent"], edgecolor=P["edge"], lw=1.0, alpha=0.55, zorder=3))


def cube(d, x0, y0, pick):
    """pick(i, j, k)가 참인 칸을 칠한다. 보이는 세 면만 그린다."""
    for i in range(NX):
        for j in range(NY):
            quad(d, [pt(x0, y0, i, j, 0), pt(x0, y0, i + 1, j, 0), pt(x0, y0, i + 1, j + 1, 0), pt(x0, y0, i, j + 1, 0)], pick(i, j, 0))
    for i in range(NX):
        for k in range(NZ):
            quad(d, [pt(x0, y0, i, NY, k), pt(x0, y0, i + 1, NY, k), pt(x0, y0, i + 1, NY, k + 1), pt(x0, y0, i, NY, k + 1)], pick(i, NY - 1, k))
    for j in range(NY):
        for k in range(NZ):
            quad(d, [pt(x0, y0, NX, j, k), pt(x0, y0, NX, j, k + 1), pt(x0, y0, NX, j + 1, k + 1), pt(x0, y0, NX, j + 1, k)], pick(NX - 1, j, k))


def draw(d):
    P, y0 = d.P, 8.6
    xs = (9, 43, 74)
    cube(d, xs[0], y0, lambda i, j, k: False)
    for i, s in enumerate(KINDS):
        d.text(xs[0] + (i + 0.5) * SX, y0 - 1.8, s, size=9.5, color=P["dim"])
    for j, s in enumerate(REGIONS):
        d.text(xs[0] - 1.0, y0 + (j + 0.5) * SY, s, size=9.5, color=P["dim"], ha="right")
    for k, s in enumerate(QUARTERS):
        x, y = pt(xs[0], y0, NX, 0, k + 0.5)
        d.text(x + 1.4, y - 1.4, s, size=9.5, color=P["dim"], ha="left")
    cube(d, xs[1], y0, lambda i, j, k: j == REGIONS.index("충남"))
    cube(d, xs[2], y0, lambda i, j, k: j in (2, 3) and i <= 1 and k == 0)
    for x, s in zip(xs, ("큐브", "슬라이스: 충남만", "다이스: 전북과 충남, 모종과 비료, 3분기")):
        d.text(x + NX * SX / 2 + 2, 2.6, s, size=10.5)


diagram("67-cube", draw, w=11, h=4.2, xmax=104, ymax=39.7)
