"""30장 5절: 세 출발점의 폐포. 칸의 번호는 그 컬럼을 데려온 규칙이고, 빈칸은 끝내 알아내지 못한 컬럼이다."""
from _common import ROW_H, badge, cell, diagram

COLS = [("order_id", 8), ("product_id", 9), ("member_id", 9), ("member_name", 10.5), ("region", 6.5), ("courier", 7),
        ("product_name", 11), ("kind", 5), ("qty", 5), ("price", 5.5)]
RULES = [(1, {"order_id"}, {"member_id"}), (2, {"member_id"}, {"member_name", "region"}), (3, {"region"}, {"courier"}),
         (4, {"product_id"}, {"product_name", "kind"}), (5, {"order_id", "product_id"}, {"qty", "price"})]
STARTS = [("order_id", {"order_id"}), ("product_id", {"product_id"}), ("둘을 함께", {"order_id", "product_id"})]
X0, STEP = 14, 5.6


def closure(start):
    """출발한 컬럼에서 더할 것이 없을 때까지 모은다. {컬럼: 데려온 규칙의 번호}."""
    got, grown = {c: 0 for c in start}, True
    while grown:
        grown = False
        for n, left, right in RULES:
            if left <= got.keys() and not right <= got.keys():
                got.update({c: n for c in right - got.keys()})
                grown = True
    return got


def draw(d):
    P, top = d.P, 20.9
    d.text(1, top - ROW_H / 2, "출발점", size=9.5, color=P["dim"], ha="left")
    x = X0
    for name, w in COLS:
        cell(d, x, top - ROW_H, w, name, P["gray"], size=8.8)
        x += w
    for r, (label, start) in enumerate(STARTS):
        got, y, x = closure(start), top - ROW_H - 1.6 - STEP * r - ROW_H, X0
        d.text(1, y + ROW_H / 2 - 0.1, label, size=10.5, ha="left")
        for name, w in COLS:
            known = name in got
            cell(d, x, y, w, "출발" if got.get(name) == 0 else "", P["blue" if known else "bg"], size=9.5, ls="-" if known else (0, (3, 3)))
            if got.get(name):
                badge(d, x + w / 2, y + ROW_H / 2, got[name])
            x += w
        full = len(got) == len(COLS)
        d.text(x + 1.6, y + ROW_H / 2 - 0.1, f"{len(got)}개", size=10.5, ha="left", color=P["accent" if full else "dim"])


diagram("30-closure", draw, w=10, h=2.2, xmax=100, ymax=22)
