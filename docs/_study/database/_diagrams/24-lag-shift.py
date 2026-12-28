"""24장 1절: 매출 열을 한 칸 내리면 LAG, 한 칸 올리면 LEAD가 되는 모습 (light/dark PNG)."""
from _common import diagram, table, cell, ROW_H

MONTHS = ["2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]
SALES = ["311000", "90000", "640000", "243000", "225000", "487500"]


def column(d, x, top, title, head, values, w):
    """값 하나짜리 열. NULL인 칸은 비워 그린다."""
    P = d.P
    d.text(x, top + 1.4, title, size=10.5, ha="left")
    y = top - ROW_H
    cell(d, x, y, w, head, P["gray"], size=9.5)
    for v in values:
        y -= ROW_H
        null = v == "NULL"
        cell(d, x, y, w, v, P["bg" if null else "blue"], color=P["dim"] if null else None)


def draw(d):
    P, top = d.P, 26.0
    ys = table(d, 37, top, "monthly", ("month", "sales"), list(zip(MONTHS, SALES)), (13, 13))
    column(d, 79, top, "LAG: 바로 앞 행", "LAG(sales)", ["NULL"] + SALES[:-1], 17)
    column(d, 4, top, "LEAD: 바로 뒤 행", "LEAD(sales)", SALES[1:] + ["NULL"], 17)
    for i in range(5):
        d.arrow(63.4, ys[i], 78.7, ys[i + 1], lw=1.7)
        d.arrow(36.6, ys[i + 1], 21.3, ys[i], lw=1.2, color=P["edge"])


diagram("24-lag-shift", draw, w=10, h=2.95, xmax=100, ymax=29.5)
