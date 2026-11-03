"""16장: 인덱스 (a, b)와 (b, a)에서 WHERE a = 1, WHERE b = 2가 찾는 위치 (원본 mermaid 대체)."""
from _common import diagram

AB = [(1, 1), (1, 2), (2, 1), (2, 2), (3, 1), (3, 2)]        # (a, b) 순 정렬
BA = [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3)]        # (b, a) 순 정렬


def draw(d):
    P = d.P
    A, O = P["accent"], P["orange"]
    col_x = [19, 59]
    row_y = [27.5, 8.5]
    cw, chh, gap = 5.6, 8.0, 0.8

    d.text(38, 43, "WHERE a = 1", size=11, weight="bold")
    d.text(78, 43, "WHERE b = 2", size=11, weight="bold")
    d.text(8.5, row_y[0] + 4, "idx_ab\n(a, b)", size=10.5, weight="bold")
    d.text(8.5, row_y[1] + 4, "idx_ba\n(b, a)", size=10.5, weight="bold")

    for ri, (entries, first) in enumerate(((AB, "a"), (BA, "b"))):
        for ci, (qcol, qval) in enumerate((("a", 1), ("b", 2))):
            x0, y0 = col_x[ci], row_y[ri]
            hits = []
            for k, (k1, k2) in enumerate(entries):
                a, b = (k1, k2) if first == "a" else (k2, k1)
                hit = (a if qcol == "a" else b) == qval
                hits.append(hit)
                x = x0 + k * (cw + gap)
                d.box(x, y0, cw, chh, P["blue"] if hit else P["chip"],
                      ec=(A if qcol == first else O) if hit else None, lw=2.2 if hit else 1.0)
                top, bot = (f"a={a}", f"b={b}") if first == "a" else (f"b={b}", f"a={a}")
                d.text(x + cw / 2, y0 + chh * 0.68, top, size=7.6, weight="bold")
                d.text(x + cw / 2, y0 + chh * 0.30, bot, size=7.6, color=P["dim"])
            usable = qcol == first
            d.text(x0 + 18.8, y0 - 3.2, "한 구간에 모여 있다: 사용 가능" if usable else "흩어져 있다: 사용 불가",
                   size=9.2, color=A if usable else O, weight="bold")


diagram("16-ab-vs-ba", draw, w=10, h=4.8, xmax=100, ymax=47)
