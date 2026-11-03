"""17장: OFFSET 페이징(앞의 9만 행을 읽고 버림)과 커서 페이징(시작 위치로 바로 이동) 비교."""
from matplotlib.lines import Line2D

from _common import diagram

X0, X1 = 22, 116           # 막대 시작·끝 (order_id 1 ~ 100,000)


def xpos(order_id):
    return X0 + (X1 - X0) * (order_id / 100000)


def line(d, x1, y1, x2, y2, color, lw=1.6):
    d.ax.add_line(Line2D([x1, x2], [y1, y2], color=color, lw=lw, zorder=3))


def bar(d, y, h):
    P = d.P
    d.box(X0, y, X1 - X0, h, P["chip"], lw=1.0)
    d.box(xpos(90000), y, xpos(91500) - xpos(90000), h, P["accent"], ec=P["accent"], lw=1.0)
    for oid, label in ((1, "1"), (90000, "90,000"), (100000, "100,000")):
        d.text(xpos(oid), y - 2.2, label, size=8, color=P["dim"])


def draw(d):
    P = d.P
    A, O = P["accent"], P["orange"]

    # OFFSET
    d.text(2, 34, "LIMIT 90000, 10", size=10, weight="bold", ha="left")
    bar(d, 31, 6)
    d.box(X0, 31, xpos(90000) - X0, 6, P["brown"], lw=1.0)
    d.text((X0 + xpos(90000)) / 2, 34, "읽고 버린다 (90,000행)", size=9.6, color=O, weight="bold")
    d.arrow(X0 + 1, 39.6, xpos(90000) + 0.6, 39.6, color=O, lw=1.8)
    d.text(xpos(90750), 41.8, "10행 반환", size=9, color=A, weight="bold")

    # 커서
    d.text(2, 13, "order_id > 90000", size=10, weight="bold", ha="left")
    d.text(2, 9.6, "LIMIT 10", size=10, weight="bold", ha="left")
    bar(d, 10, 6)
    d.box(xpos(78000) - 6, 21.5, 12, 5, P["blue"])
    d.text(xpos(78000), 24, "PK 인덱스", size=8.6)
    d.arrow(xpos(78000) + 4, 21.3, xpos(90000) + 0.6, 16.4, color=A, lw=2)
    d.text(xpos(52000), 23.8, "시작 위치로 바로 이동", size=9.6, color=A, weight="bold")
    d.text(xpos(90750), 3.4, "10행만 읽는다", size=9, color=A, weight="bold")


diagram("17-offset-vs-cursor", draw, w=11.5, h=4.4, xmax=120, ymax=46)
