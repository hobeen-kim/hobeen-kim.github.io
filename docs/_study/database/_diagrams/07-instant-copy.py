"""7장 3절: 컬럼을 더하면 정의만 바뀌고, 타입을 바꾸면 모든 행을 새 테이블에 옮겨 적는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, cell, diagram, table

ROWS = [("1", "농장000001"), ("2", "농장000002"), ("…", "…"), ("300000", "농장300000")]


def draw(d):
    P = d.P
    top = 20.6

    # 왼쪽: 정의에 컬럼 하나가 늘었을 뿐, 행은 그대로다
    d.text(1, 26.4, "컬럼을 더할 때: 정의만 고친다", size=11, ha="left")
    ys = table(d, 1, top, "member", ("id", "name"), ROWS, (9, 13))
    cell(d, 23, top - ROW_H, 11, "phone", P["gray"], size=9.5)
    d.ax.add_patch(Rectangle((23, top - ROW_H), 11, ROW_H, facecolor="none", edgecolor=P["accent"], lw=2.6, zorder=6))
    for (no, _), y in zip(ROWS, ys):
        cell(d, 23, y - ROW_H / 2, 11, "…" if no == "…" else "NULL", P["bg"], color=P["dim"], ls=(0, (3, 3)))

    # 오른쪽: 새 테이블에 모두 옮겨 적는다
    d.text(44, 26.4, "타입을 바꿀 때: 모든 행을 옮겨 적는다", size=11, ha="left")
    old = table(d, 44, top, "name VARCHAR(30)", ("id", "name"), ROWS, (9, 13))
    new = table(d, 77, top, "name VARCHAR(100)", ("id", "name"), ROWS, (9, 13))
    d.ax.add_patch(Rectangle((86, top - ROW_H), 13, ROW_H, facecolor="none", edgecolor=P["accent"], lw=2.6, zorder=6))
    for a, b in zip(old, new):
        d.arrow(66.6, a, 76.6, b, lw=1.7)


diagram("07-instant-copy", draw, w=10, h=2.85, xmax=100, ymax=28.5)
