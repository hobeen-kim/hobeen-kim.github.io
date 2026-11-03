"""3장: 외래 키 옵션(CASCADE, SET NULL, RESTRICT)별로 부모 행을 지웠을 때 자식 행의 변화."""
from _common import diagram


def mini_table(d, x, top, w, head, rows, faded=(), hl_cells=(), mark=None):
    """head: (왼쪽, 오른쪽) 머리글. rows: (왼쪽, 오른쪽) 목록.
    faded: 지워진 행 번호, hl_cells: 강조할 (행, 열) 칸, mark: 강조 테두리를 둘 행 번호."""
    P = d.P
    d.box(x, top - 4, w, 4, P["gray"], lw=1.0)
    d.text(x + w * 0.3, top - 2, head[0], size=8.6, weight="bold")
    d.text(x + w * 0.74, top - 2, head[1], size=8.6, weight="bold")
    for i, (a, b) in enumerate(rows):
        y = top - 8 - i * 4
        gone = i in faded
        ec = P["orange"] if mark == i else None
        d.box(x, y, w, 4, P["chip"], ec=ec, lw=1.8 if mark == i else 1.0,
              alpha=0.45 if gone else 1.0)
        for col, val in ((0, a), (1, b)):
            cx = x + w * (0.3 if col == 0 else 0.74)
            color = P["dim"] if gone else (P["orange"] if (i, col) in hl_cells else P["text"])
            d.text(cx, y + 2, val, size=9, color=color,
                   weight="bold" if (i, col) in hl_cells else "normal")
        if gone:
            d.ax.plot([x + 1.2, x + w - 1.2], [y + 2, y + 2], color=P["orange"], lw=1.5, zorder=6)


def draw(d):
    P = d.P
    d.ax.set_ylim(10, 55)  # 아래쪽 빈 공간을 잘라낸다
    # 왼쪽: 부모와 자식
    d.text(15, 52, "customers (부모)", size=10.5, weight="bold")
    mini_table(d, 3, 50, 24, ("customer_id", "name"), [("1", "김민준"), ("2", "이서연")], mark=0)
    d.text(29, 44, "삭제", size=9, color=P["orange"], ha="left")
    d.text(15, 33, "orders (자식)", size=10.5, weight="bold")
    mini_table(d, 3, 31, 24, ("order_id", "customer_id"),
               [("101", "1"), ("102", "1"), ("103", "2")])
    d.arrow(27.6, 19, 27.6, 41.5, color=P["violet"], rad=0.55, lw=1.4)
    d.text(31.3, 30, "FK", size=9, color=P["violet"])

    # 가운데 화살표
    d.arrow(35, 30, 41.5, 30, lw=2.2)
    d.text(38.2, 33.2, "고객 1\n삭제", size=9, color=P["accent"])

    # 오른쪽: 옵션별 결과
    panels = [
        (43, "CASCADE", "blue", dict(faded=(0, 1)), "주문 101, 102도 삭제"),
        (62, "SET NULL", "green", dict(hl_cells=((0, 1), (1, 1))), "FK 값을 NULL로"),
        (81, "RESTRICT, NO ACTION", "brown", dict(), "ERROR 1451, 삭제 거부"),
    ]
    rows_after = {
        "CASCADE": [("101", "1"), ("102", "1"), ("103", "2")],
        "SET NULL": [("101", "NULL"), ("102", "NULL"), ("103", "2")],
        "RESTRICT, NO ACTION": [("101", "1"), ("102", "1"), ("103", "2")],
    }
    w = 17
    for x, name, color, kw, note in panels:
        d.box(x, 45, w, 6, P[color])
        d.text(x + w / 2, 48, name, size=9.6, weight="bold")
        mini_table(d, x, 41, w, ("order_id", "customer_id"), rows_after[name], **kw)
        d.text(x + w / 2, 18.5, note, size=9,
               color=P["orange"] if name.startswith("RESTRICT") else P["dim"])
        parent = "고객 1 남음" if name.startswith("RESTRICT") else "고객 1 삭제됨"
        d.text(x + w / 2, 14, parent, size=9, color=P["dim"])


diagram("03-fk-actions", draw, w=12, h=5.4, xmax=100, ymax=55)
