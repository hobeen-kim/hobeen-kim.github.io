"""27장 2절: 셀렉트가 행을, 프로젝트가 컬럼을 골라 가격표가 되는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, diagram, table

PRODUCT = [("1", "토마토 모종", "모종", "1200", "480"), ("2", "고추 모종", "모종", "1500", "300"),
           ("3", "상추 모종", "모종", "800", "650"), ("4", "딸기 모종", "모종", "2500", "40"),
           ("5", "퇴비 20kg", "비료", "4500", "120"), ("6", "요소 비료 20kg", "비료", "12000", "35"),
           ("7", "모종삽", "도구", "3000", "80"), ("8", "물뿌리개", "도구", "8500", "0")]
WIDTHS = (5, 15, 8, 8, 8)


def draw(d):
    P = d.P
    top = 33.6
    ys = table(d, 1, top, "product", ("id", "name", "kind", "price", "stock"), PRODUCT, WIDTHS, dim=(4, 5, 6, 7))
    # π가 남기는 두 컬럼
    for c in (1, 3):
        x = 1 + sum(WIDTHS[:c])
        d.ax.add_patch(Rectangle((x, ys[3] - ROW_H / 2), WIDTHS[c], ROW_H * 5, facecolor="none",
                                 edgecolor=P["accent"], linewidth=2.6, zorder=6))

    mid = (ys[0] + ys[3]) / 2
    d.text(59.7, mid + 6.0, "σ[kind = '모종']", size=10.5)
    d.text(59.7, mid + 3.0, "네 행을 고른다", size=10, color=P["dim"])
    d.arrow(46.2, mid, 73.6, mid)
    d.text(59.7, mid - 3.0, "π[name, price]", size=10.5)
    d.text(59.7, mid - 6.0, "두 컬럼을 남긴다", size=10, color=P["dim"])
    table(d, 74, top, "결과", ("name", "price"), [(r[1], r[3]) for r in PRODUCT[:4]], (15, 9))


diagram("27-select-project", draw, w=10, h=3.65, xmax=100, ymax=36.5)
