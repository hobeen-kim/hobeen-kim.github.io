"""25장: 스노플레이크 스키마. product_dim의 분류를 category_dim으로 떼어 냈다."""
from _common import diagram

HH, RH = 4.2, 3.2   # 머리 높이, 행 높이


def table(d, x, y_top, w, name, rows, fc):
    """rows: [(컬럼, 타입, 키)]. (위쪽 y, 아래쪽 y, 행별 가운데 y 목록)을 돌려준다."""
    P = d.P
    d.box(x, y_top - HH, w, HH, fc)
    d.text(x + w / 2, y_top - HH / 2, name, size=10, weight="bold")
    body_h = RH * len(rows) + 0.6
    d.box(x, y_top - HH - body_h, w, body_h, P["chip"], lw=1.2)
    ys = []
    for i, (col, typ, key) in enumerate(rows):
        y = y_top - HH - 0.3 - RH * (i + 0.5)
        ys.append(y)
        d.text(x + 1.2, y, col, size=9, ha="left")
        d.text(x + w - 5.2, y, typ, size=8.3, color=P["dim"], ha="right")
        if key:
            d.text(x + w - 1.0, y, key, size=8.3, color=P["accent"], ha="right", weight="bold")
    return y_top, y_top - HH - body_h, ys


def link(d, p_fact, p_dim, label, lpos):
    """팩트(N) 쪽 점에서 디멘션(1) 쪽 점으로 잇는 선. 끝 가까이에 N과 1을 적는다."""
    P = d.P
    (x1, y1), (x2, y2) = p_fact, p_dim
    d.ax.plot([x1, x2], [y1, y2], color=P["edge"], lw=1.5, zorder=1)
    for (xa, ya), (xb, yb), s in (((x1, y1), (x2, y2), "N"), ((x2, y2), (x1, y1), "1")):
        t = 0.12
        mx, my = xa + (xb - xa) * t, ya + (yb - ya) * t
        if abs(xa - xb) < 0.01:          # 세로선이면 옆에 적는다
            d.text(mx + 1.4, my, s, size=9, color=P["dim"])
        else:
            d.text(mx, my + 1.4, s, size=9, color=P["dim"])
    d.ax.text(lpos[0], lpos[1], label, fontsize=9, color=P["dim"], ha="center", va="center",
              zorder=6, bbox=dict(facecolor=P["bg"], edgecolor="none", pad=1.5))


def draw(d):
    P = d.P
    fact = [("sale_id", "int", "PK"), ("date_id", "int", "FK"), ("product_id", "int", "FK"),
            ("customer_id", "int", "FK"), ("quantity", "int", ""), ("amount", "decimal", "")]
    date = [("date_id", "int", "PK"), ("full_date", "date", ""), ("year", "int", ""),
            ("quarter", "int", ""), ("month", "int", ""), ("day_of_week", "string", "")]
    prod = [("product_id", "int", "PK"), ("product_name", "string", ""),
            ("category_id", "int", "FK"), ("brand", "string", ""), ("unit_price", "decimal", "")]
    cate = [("category_id", "int", "PK"), ("category_name", "string", "")]
    cust = [("customer_id", "int", "PK"), ("customer_name", "string", ""),
            ("region", "string", ""), ("grade", "string", "")]

    ft, fb, fy = table(d, 37.5, 25.5, 25, "SALES_FACT", fact, P["blue"])
    dt, db, dy = table(d, 2, 41, 25, "DATE_DIM", date, P["green"])
    pt, pb, py = table(d, 73, 31.5, 25, "PRODUCT_DIM", prod, P["green"])
    kt, kb, ky = table(d, 73, 50.2, 25, "CATEGORY_DIM", cate, P["purple"])
    ct, cb, cy = table(d, 37.5, 50.2, 25, "CUSTOMER_DIM", cust, P["green"])

    link(d, (37.5, fy[1]), (27, dy[0]), "date_id", (32.2, (fy[1] + dy[0]) / 2))
    link(d, (62.5, fy[2]), (73, py[0]), "product_id", (67.8, (fy[2] + py[0]) / 2))
    link(d, (50, ft), (50, cb), "customer_id", (50, (ft + cb) / 2))
    link(d, (85.5, pt), (85.5, kb), "category_id", (85.5, (pt + kb) / 2))


diagram("25-snowflake-schema", draw, w=13, h=6.6, ymax=50.77)
