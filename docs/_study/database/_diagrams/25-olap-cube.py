"""25장: 데이터 큐브(상품 × 지역 × 시간)와 Slice, Dice로 잘라 낸 부분."""
from matplotlib.patches import Polygon

from _common import diagram

N, S = 4, 4.0            # 축마다 칸 수, 앞면 칸 크기
OX, OY = 1.9, 1.5        # 깊이(시간) 방향 한 칸의 이동


def pt(x0, y0, i, j, k):
    return (x0 + i * S + k * OX, y0 + j * S + k * OY)


def quad(d, pts, hl):
    P = d.P
    d.ax.add_patch(Polygon(pts, closed=True, facecolor=P["chip"], edgecolor=P["edge"],
                           lw=1.0, zorder=2))
    if hl:
        d.ax.add_patch(Polygon(pts, closed=True, facecolor=P["accent"], edgecolor=P["edge"],
                               lw=1.0, alpha=0.45, zorder=3))


def cube(d, x0, y0, pick):
    """pick(i, j, k) 가 참인 칸을 강조한다."""
    for i in range(N):            # 앞면 (k = 0)
        for j in range(N):
            quad(d, [pt(x0, y0, i, j, 0), pt(x0, y0, i + 1, j, 0),
                     pt(x0, y0, i + 1, j + 1, 0), pt(x0, y0, i, j + 1, 0)], pick(i, j, 0))
    for i in range(N):            # 윗면 (j = N - 1 칸의 위)
        for k in range(N):
            quad(d, [pt(x0, y0, i, N, k), pt(x0, y0, i + 1, N, k),
                     pt(x0, y0, i + 1, N, k + 1), pt(x0, y0, i, N, k + 1)], pick(i, N - 1, k))
    for j in range(N):            # 오른쪽 면 (i = N - 1 칸의 오른쪽)
        for k in range(N):
            quad(d, [pt(x0, y0, N, j, k), pt(x0, y0, N, j, k + 1),
                     pt(x0, y0, N, j + 1, k + 1), pt(x0, y0, N, j + 1, k)], pick(N - 1, j, k))


def draw(d):
    P = d.P
    y0 = 9
    xs = [8, 41, 74]

    # 1. 큐브와 축 이름
    cube(d, xs[0], y0, lambda i, j, k: False)
    d.text(xs[0] + N * S / 2, y0 - 2.2, "상품", size=10)
    d.text(xs[0] - 2.6, y0 + N * S / 2, "지역", size=10)
    ex, ey = pt(xs[0], y0, N, 0, N / 2)
    d.text(ex + 3.6, ey - 0.6, "시간", size=10)
    d.text(xs[0] + 11.5, 2.0, "큐브: 상품 × 지역 × 시간", size=10, color=P["dim"])

    # 2. Slice: 시간 = 첫 분기 한 장
    cube(d, xs[1], y0, lambda i, j, k: k == 0)
    d.text(xs[1] + 11.5, 2.0, "Slice: 시간 = 2024년 1분기 한 장", size=10, color=P["dim"])

    # 3. Dice: 상품 2 × 지역 2 × 시간 2
    cube(d, xs[2], y0, lambda i, j, k: i >= 2 and j >= 2 and k <= 1)
    d.text(xs[2] + 11.5, 2.0, "Dice: 상품 2 × 지역 2 × 분기 2", size=10, color=P["dim"])


diagram("25-olap-cube", draw, w=13, h=4.42, ymax=34.0)
