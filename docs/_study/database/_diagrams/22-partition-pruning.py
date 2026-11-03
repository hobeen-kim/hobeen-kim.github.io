"""22장 2절: 파티션 키 범위 조건은 한 파티션만 읽고, 컬럼을 함수로 감싸면 모든 파티션을 읽는다."""
from _common import diagram


def draw(d):
    P = d.P
    names = ("p2022", "p2023", "p2024", "p_future")
    rows = [
        (25.0, "프루닝 됨",
         "WHERE order_date >= '2024-01-01'\n  AND order_date < '2025-01-01'",
         {"p2024"}, "파티션 키 컬럼 그대로 범위 조건"),
        (4.0, "프루닝 안 됨",
         "WHERE YEAR(order_date) = 2024",
         set(names), "파티션 키 컬럼을 함수로 감쌌다"),
    ]
    for y, tag, cond, read, note in rows:
        ok = len(read) == 1
        d.box(1, y, 36, 15, P["gray"], lw=1.0)
        d.ax.patches[-1].set_zorder(0.1)
        d.text(3, y + 12.2, tag, size=10, weight="bold", ha="left",
               color=P["accent"] if ok else P["orange"])
        d.ax.text(3, y + 6.2, cond, fontsize=8.6, family="Menlo", color=P["text"],
                  ha="left", va="center", zorder=5)
        d.text(3, y + 2.2, note, size=8.2, ha="left", color=P["dim"])
        d.arrow(37.5, y + 7.5, 43.5, y + 7.5, lw=1.8)
        x = 44.5
        for name in names:
            hit = name in read
            fc = P["green"] if hit else P["chip"]
            ec = P["accent"] if hit else P["edge"]
            d.box(x, y + 1.5, 12.5, 12, fc, ec=ec, lw=2.0 if hit else 1.0)
            if not hit:
                d.ax.patches[-1].set_linestyle((0, (4, 3)))
            d.text(x + 6.25, y + 9.6, name, size=9.2, weight="bold",
                   color=P["text"] if hit else P["dim"])
            d.text(x + 6.25, y + 5.0, "읽음" if hit else "건너뜀", size=8.6,
                   color=P["accent"] if hit else P["dim"])
            x += 13.6


diagram("22-partition-pruning", draw, w=12, h=4.2, xmax=100, ymax=41)
