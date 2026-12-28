"""32장 3절: 원본 하나와 거기서 셈해 겹쳐 둔 값 둘. 사본마다 맞추는 길이 따로 있어야 한다."""
from _common import ROW_H, diagram, table


def draw(d):
    P, x1, x2 = d.P, 43, 69
    table(d, 1, 16.6, "order_item", ("order_id", "product_id", "qty", "price"),
          [("20418", "1", "100 → 120", "1200")], (9, 10.5, 13, 8))
    table(d, 70, 23.4, "orders", ("id", "total"), [("20418", "120000")], (10, 13), marks={(0, 1): "brown"})
    table(d, 70, 10.0, "monthly_summary", ("month", "sales"), [("2026-12", "487500")], (10, 13), marks={(0, 1): "brown"})
    d.text(1 + 9 + 10.5 + 13 / 2, 16.6 - 2 * ROW_H - 1.8, "원본", size=10, color=P["dim"])

    start, up, down = 16.6 - ROW_H, 23.4 - ROW_H, 10.0 - ROW_H
    for y in (up, down):
        d.path([(x1 - 1.2, start), (x1 + 1.4, start), (x1 + 1.4, y), (x2, y)], lw=1.8)
        d.text(94.6, y - ROW_H / 2, "사본", size=10, color=P["dim"], ha="left")
    mid = (x1 + 1.4 + x2) / 2
    d.text(mid, up + 1.6, "함께 고치거나 트리거로", size=10)
    d.text(mid, up - 1.8, "곧바로 맞는다", size=9.5, color=P["dim"])
    d.text(mid, down + 1.6, "새벽마다 다시 더해서", size=10)
    d.text(mid, down - 1.8, "새벽까지는 옛 값이다", size=9.5, color=P["dim"])


diagram("32-copies", draw, w=10, h=2.7, xmax=100, ymax=27)
