"""11장 4절: 상품 여덟 행이 FROM, WHERE, SELECT, ORDER BY, LIMIT을 차례로 지나 두 행이 되는 과정 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, diagram, table

PRODUCT = [("토마토 모종", 1200, 480), ("고추 모종", 1500, 300), ("상추 모종", 800, 650), ("딸기 모종", 2500, 40),
           ("퇴비 20kg", 4500, 120), ("요소 비료 20kg", 12000, 35), ("모종삽", 3000, 80), ("물뿌리개", 8500, 0)]
KEPT = [r for r in PRODUCT if r[1] * r[2] > 500000]
MADE = [(n, p * s) for n, p, s in KEPT]
SORTED = sorted(MADE, key=lambda r: -r[1])
RAW, OUT = (14, 7.5, 7), (14, 10)


def show(rows):
    return [tuple(str(v) for v in r) for r in rows]


def draw(d):
    P, top, low = d.P, 34.0, 15.0
    fx, wx, sx, lx = 1, 38, 75, 42.5
    fy = table(d, fx, top, "FROM product", ("name", "price", "stock"), show(PRODUCT), RAW)
    wy = table(d, wx, top, "WHERE price * stock > 500000", ("name", "price", "stock"), show(KEPT), RAW)
    sy = table(d, sx, top, "SELECT name, … AS amount", ("name", "amount"), show(MADE), OUT)
    oy = table(d, sx, low, "ORDER BY amount DESC", ("name", "amount"), show(SORTED), OUT)
    table(d, lx, low, "LIMIT 2", ("name", "amount"), show(SORTED[:2]), OUT)

    # amount는 SELECT에서 처음 생긴다
    d.ax.add_patch(Rectangle((sx + 14, top - 4 * ROW_H), 10, 4 * ROW_H, facecolor="none",
                             edgecolor=P["accent"], linewidth=2.6, zorder=6))
    d.arrow(fx + 29.2, wy[1], wx - 0.6, wy[1], lw=1.8)
    d.arrow(wx + 29.2, sy[1], sx - 0.6, sy[1], lw=1.8)
    d.arrow(sx + 21, top - 4 * ROW_H - 0.5, sx + 21, low + 0.4, lw=1.8)
    d.arrow(sx - 0.7, oy[0], lx + 24.6, oy[0], lw=1.8)
    assert len(fy) == 8


diagram("11-row-pipeline", draw, w=10, h=3.7, xmax=100, ymax=37)
