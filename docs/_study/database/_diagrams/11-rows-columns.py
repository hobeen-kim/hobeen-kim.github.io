"""11장 1절: WHERE가 가로로 행을 남기고 SELECT가 세로로 컬럼을 골라, 둘이 만나는 칸만 결과가 되는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, diagram, table

HEAD = ("id", "name", "kind", "price", "stock")
WIDTHS = (6, 16, 8, 9, 8)
ROWS = [("1", "토마토 모종", "모종", "1200", "480"), ("2", "고추 모종", "모종", "1500", "300"),
        ("3", "상추 모종", "모종", "800", "650"), ("4", "딸기 모종", "모종", "2500", "40"),
        ("5", "퇴비 20kg", "비료", "4500", "120"), ("6", "요소 비료 20kg", "비료", "12000", "35"),
        ("7", "모종삽", "도구", "3000", "80"), ("8", "물뿌리개", "도구", "8500", "0")]
KEPT = [i for i, r in enumerate(ROWS) if int(r[4]) < 100]


def outline(d, x, top, w, n):
    """머리칸부터 n행까지 컬럼 하나를 굵은 테두리로 두른다."""
    d.ax.add_patch(Rectangle((x, top - ROW_H * (n + 1)), w, ROW_H * (n + 1), facecolor="none",
                             edgecolor=d.P["accent"], linewidth=2.6, zorder=6))


def draw(d):
    P, top = d.P, 35.0
    ys = table(d, 1, top, "product", HEAD, ROWS, WIDTHS, dim=[i for i in range(8) if i not in KEPT])
    outline(d, 7, top, 16, 8)
    outline(d, 40, top, 8, 8)

    d.text(50, top - ROW_H / 2, "stock < 100", size=9.5, color=P["dim"], ha="left")
    for i, y in enumerate(ys):
        ok = i in KEPT
        d.text(50, y - 0.1, "참" if ok else "거짓", size=10, color=P["accent"] if ok else P["dim"],
               weight="bold" if ok else "normal", ha="left")

    rtop = top - 3 * ROW_H
    ry = table(d, 76, rtop, "결과", ("name", "stock"), [(ROWS[i][1], ROWS[i][4]) for i in KEPT], (16, 7))
    outline(d, 76, rtop, 16, 4)
    outline(d, 92, rtop, 7, 4)
    for i, y in zip(KEPT, ry):
        d.arrow(54, ys[i], 75.4, y, lw=1.7)

    d.text(1, 1.2, "칠한 행: WHERE가 남긴 행", size=9.5, color=P["dim"], ha="left")
    d.text(28, 1.2, "굵은 테두리: SELECT가 고른 컬럼", size=9.5, color=P["accent"], ha="left")


diagram("11-rows-columns", draw, w=10, h=3.85, xmax=100, ymax=38.5)
