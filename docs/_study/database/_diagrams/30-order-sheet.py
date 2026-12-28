"""30장 1절: 주문 넷을 담은 order_sheet의 여덟 행. 위의 행에 이미 적은 사실을 또 적은 칸은 바탕이 다르다."""
from matplotlib.patches import Rectangle

from _common import diagram, table

HEAD = ("order_id", "product_id", "member_id", "member_name", "region", "courier", "product_name", "kind", "qty", "price")
WIDTHS = (9, 10.5, 10.5, 14, 8, 10, 15, 7, 6, 8)
MEMBER = {1041: ("언덕농원", "강원"), 1042: ("민지네 농장", "전북"), 1043: ("초록영농조합", "충남")}
COURIER = {"강원": "산들택배", "충남": "산들택배", "전북": "들판택배"}
PRODUCT = {1: ("토마토 모종", "모종"), 2: ("고추 모종", "모종"), 3: ("상추 모종", "모종"),
           5: ("퇴비 20kg", "비료"), 6: ("요소 비료 20kg", "비료")}
ITEMS = [(20410, 3, 1042, 120, 800), (20410, 5, 1042, 4, 4500), (20411, 1, 1043, 150, 1200), (20411, 2, 1043, 40, 1500),
         (20411, 6, 1043, 3, 12000), (20413, 5, 1041, 20, 4500), (20415, 1, 1043, 100, 1200), (20415, 6, 1043, 5, 12000)]


def rows_and_marks():
    """행과, 되풀이된 칸의 자리. 사실은 (정하는 것, 정해지는 컬럼)으로 센다."""
    rows, marks, seen = [], {}, set()
    for r, (order, product, member, qty, price) in enumerate(ITEMS):
        name, region = MEMBER[member]
        pname, kind = PRODUCT[product]
        rows.append([str(v) for v in (order, product, member, name, region, COURIER[region], pname, kind, qty, price)])
        facts = {2: ("order", order), 3: ("member", member), 4: ("member", member), 5: ("region", region),
                 6: ("product", product), 7: ("product", product)}
        for c, key in facts.items():
            if (key, c) in seen:
                marks[(r, c)] = "brown"
        seen.update((key, c) for c, key in facts.items())
    return rows, marks


def draw(d):
    rows, marks = rows_and_marks()
    table(d, 1, 36.6, "order_sheet", HEAD, rows, WIDTHS, marks=marks)
    d.ax.add_patch(Rectangle((1, 1.0), 3.2, 2.2, facecolor=d.P["brown"], edgecolor=d.P["edge"], linewidth=1.0))
    d.text(5.2, 2.0, f"위의 행에 이미 적은 사실을 또 적은 칸 ({len(marks)}칸)", size=9.5, color=d.P["dim"], ha="left")


diagram("30-order-sheet", draw, w=10, h=4.0, xmax=100, ymax=40)
