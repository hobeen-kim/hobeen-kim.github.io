"""16장 2절: 상품 여덟 행이 종류마다 묶여 결과의 세 행이 되는 모습 (light/dark PNG)."""
from _common import diagram, table

ROWS = [("토마토 모종", "모종", "1200"), ("고추 모종", "모종", "1500"), ("상추 모종", "모종", "800"),
        ("딸기 모종", "모종", "2500"), ("퇴비 20kg", "비료", "4500"), ("요소 비료 20kg", "비료", "12000"),
        ("모종삽", "도구", "3000"), ("물뿌리개", "도구", "8500")]
GROUPS = [("모종", 0, 3, 0), ("비료", 4, 5, 2), ("도구", 6, 7, 1)]  # 이름, 첫 행, 끝 행, 결과의 몇째 행인가


def draw(d):
    P, top = d.P, 33.4
    ys = table(d, 1, top, "product", ("name", "kind", "price"), ROWS, (18, 9, 10))
    out = table(d, 66, top - 7.4, "결과", ("kind", "products", "avg_price"),
                [("모종", "4", "1500"), ("도구", "2", "5750"), ("비료", "2", "8250")], (10, 11, 12))
    for name, a, b, r in GROUPS:
        hi, lo, mid = ys[a] + 1.3, ys[b] - 1.3, (ys[a] + ys[b]) / 2
        d.ax.plot([39.2, 40.6, 40.6, 39.2], [hi, hi, lo, lo], color=P["accent"], lw=1.6, zorder=3)
        d.text(42.2, mid - 0.1, f"{name} {b - a + 1}행", size=10, ha="left")
        d.arrow(49.8, mid, 65.6, out[r], lw=1.7)


diagram("16-groups", draw, w=10, h=3.63, xmax=100, ymax=36.3)
