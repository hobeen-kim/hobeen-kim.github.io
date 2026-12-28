"""30장 2절: order_sheet에서 삽입, 갱신, 삭제 이상이 난 자리."""
from _common import ROW_H, badge, cell, diagram, table

HEAD = ("order_id", "product_id", "member_id", "member_name", "region", "courier")
WIDTHS = (9, 10.5, 10.5, 16, 8, 10)
OLD, NEW = "초록영농조합", "초록들영농조합"
ROWS = [("20410", "3", "1042", "민지네 농장", "전북", "들판택배"), ("20410", "5", "1042", "민지네 농장", "전북", "들판택배"),
        ("20411", "1", "1043", OLD, "충남", "산들택배"), ("20411", "2", "1043", OLD, "충남", "산들택배"),
        ("20411", "6", "1043", OLD, "충남", "산들택배"), ("20413", "5", "1041", "언덕농원", "강원", "산들택배"),
        ("20415", "1", "1043", NEW, "충남", "산들택배"), ("20415", "6", "1043", NEW, "충남", "산들택배")]
NEWCOMER = ("NULL", "NULL", "1045", "들꽃마을", "전북", "들판택배")
GONE = 5
X0, RIGHT = 1, 1 + sum(WIDTHS)


def dashed_row(d, y, values, colors):
    x = X0
    for w, s, color in zip(WIDTHS, values, colors):
        cell(d, x, y, w, s, d.P["bg"], color=color, ls=(0, (3, 3)))
        x += w


def bracket(d, top, bottom):
    x = RIGHT + 1.2
    d.ax.plot([x, x + 1.2, x + 1.2, x], [top, top, bottom, bottom], color=d.P["edge"], lw=1.4, zorder=4)


def label(d, y, n, name, why):
    badge(d, RIGHT + 5.4, y, n)
    d.text(RIGHT + 7.8, y - 0.1, name, size=11, ha="left")
    d.text(RIGHT + 16.6, y - 0.1, why, size=9.5, color=d.P["dim"], ha="left")


def draw(d):
    P, half = d.P, ROW_H / 2
    rows = [("",) * len(HEAD) if r == GONE else row for r, row in enumerate(ROWS)]
    ys = table(d, X0, 40.6, "order_sheet", HEAD, rows, WIDTHS, marks={(r, 3): "brown" for r in (2, 3, 4, 6, 7)})
    dashed_row(d, ys[GONE] - half, ROWS[GONE], [P["dim"]] * 6)
    y = ys[-1] - half - 2.0 - ROW_H
    dashed_row(d, y, NEWCOMER, [P["orange"]] * 2 + [None] * 4)

    bracket(d, ys[2] + half - 0.5, ys[4] - half + 0.5)
    bracket(d, ys[6] + half - 0.5, ys[7] - half + 0.5)
    label(d, ys[3], 2, "갱신 이상", "옛 이름이 남은 행")
    label(d, (ys[6] + ys[7]) / 2, 2, "갱신 이상", "새 이름으로 고친 행")
    label(d, ys[GONE], 3, "삭제 이상", "지운 행")
    label(d, y + half, 1, "삽입 이상", "들어가지 못한 행")


diagram("30-three-anomalies", draw, w=10, h=4.4, xmax=100, ymax=44)
