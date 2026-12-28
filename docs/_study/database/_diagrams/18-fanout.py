"""18장 2절: 민지네 농장의 주문 넷이 상품과 그대로 이으면 일곱 행, 먼저 묶고 이으면 네 행이 되는 모습 (light/dark PNG)."""
from _common import ROW_H, cell, diagram, table

ITEMS = [("20406", "상추 모종", "40000"), ("20406", "모종삽", "6000"), ("20410", "상추 모종", "96000"),
         ("20410", "퇴비 20kg", "18000"), ("20414", "딸기 모종", "150000"), ("20414", "모종삽", "3000"),
         ("20418", "토마토 모종", "120000")]
ORDERS = ["20406", "20410", "20414", "20418"]


def orders(d, x, ys):
    """주문 네 행. 이을 행의 높이에 맞춰 띄워 놓는다."""
    for no, y in zip(ORDERS, ys):
        cell(d, x, y - ROW_H / 2, 9, no, d.P["blue"])


def draw(d):
    P = d.P
    top = 30.6
    d.text(1, top + 5.6, "그대로 이으면 7행", size=11.5, weight="bold", ha="left")
    ys = table(d, 26, top, "이은 결과", ("o.id", "상품", "금액"), ITEMS, (9, 13, 10))
    rows = {no: [y for (o, _, _), y in zip(ITEMS, ys) if o == no] for no in ORDERS}
    mid = [sum(rows[no]) / len(rows[no]) for no in ORDERS]
    d.text(1, top + 1.4, "orders", size=10.5, ha="left")
    cell(d, 1, top - ROW_H, 9, "id", P["gray"], size=9.5)
    orders(d, 1, mid)
    for no, m in zip(ORDERS, mid):
        for y in rows[no]:
            d.arrow(10.5, m, 25.7, y, lw=1.7)

    d.ax.plot([63, 63], [1.5, top + 6.6], color=P["edge"], lw=1.0, ls=(0, (3, 3)), zorder=1)
    d.text(67, top + 5.6, "먼저 묶고 이으면 4행", size=11.5, weight="bold", ha="left")
    sums = [(no, str(sum(int(a) for o, _, a in ITEMS if o == no))) for no in ORDERS]
    ts = table(d, 80, top, "이은 결과", ("o.id", "금액"), sums, (9, 10))
    d.text(67, top + 1.4, "orders", size=10.5, ha="left")
    cell(d, 67, top - ROW_H, 9, "id", P["gray"], size=9.5)
    orders(d, 67, ts)
    for y in ts:
        d.arrow(76.4, y, 79.7, y, lw=1.7)


diagram("18-fanout", draw, w=10, h=3.8, xmax=100, ymax=38)
