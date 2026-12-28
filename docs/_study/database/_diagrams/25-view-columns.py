"""25장 2절: 두 테이블의 칸 가운데 고른 것만 모여 배송 목록 뷰가 되고 나머지는 가려지는 모습 (light/dark PNG)."""
from _common import diagram, cell, table, ROW_H

ORDERS = [("20415", "1043", "2026-11-11", "done"), ("20416", "1046", "2026-11-27", "done"),
          ("20417", "1044", "2026-12-08", "shipping"), ("20418", "1042", "2026-12-19", "paid")]
MEMBER = [("1042", "민지네 농장", "전북", "minji@…", "2026-01-15"), ("1043", "초록영농조합", "충남", "order@…", "2026-02-02"),
          ("1044", "햇살농협", "경남", "buy@…", "2026-02-20")]
VIEW = [("20417", "햇살농협", "경남", "2026-12-08", "shipping"), ("20418", "민지네 농장", "전북", "2026-12-19", "paid")]


def source(d, x, top, title, head, rows, widths, shown_rows, shown_cols):
    """뷰가 고른 칸은 파랗게, 가려지는 칸은 흐리게 그린다."""
    P = d.P
    d.text(x, top + 1.4, title, size=10.5, ha="left")
    y = top - ROW_H
    for r, row in enumerate([head] + rows):
        cx = x
        for c, (w, s) in enumerate(zip(widths, row)):
            if r == 0:
                cell(d, cx, y, w, s, P["gray"], size=9.5)
            else:
                on = r - 1 in shown_rows and c in shown_cols
                cell(d, cx, y, w, s, P["blue" if on else "bg"], color=None if on else P["dim"], size=9.5)
            cx += w
        y -= ROW_H
    return y + ROW_H


def draw(d):
    top = 38.4
    low_o = source(d, 1, top, "orders", ("id", "member_id", "ordered_at", "status"), ORDERS, (8, 10.5, 11.5, 9), {2, 3}, {0, 2, 3})
    low_m = source(d, 46, top, "member", ("id", "name", "region", "email", "joined_on"), MEMBER, (7, 13.5, 8.5, 12, 12), {0, 2}, {1, 2})
    vtop = 13.0
    table(d, 25, vtop, "delivery_list", ("id", "name", "region", "ordered_at", "status"), VIEW, (8, 13.5, 8.5, 12, 9))
    d.arrow(30, low_o - 0.5, 34, vtop + 3.2, lw=1.8)
    d.arrow(66, low_m - 0.5, 60, vtop + 3.2, lw=1.8)


diagram("25-view-columns", draw, w=10, h=4.2, xmax=100, ymax=42)
