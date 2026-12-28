"""20장 5절: 종류마다 최고가를 한 번만 셈해 세 행으로 만들고, 상품 여덟 행을 거기에 이어 짝을 찾는 모습 (light/dark PNG)."""
from _common import badge, diagram, table

PRODUCT = [("토마토 모종", "모종", 1200), ("고추 모종", "모종", 1500), ("상추 모종", "모종", 800),
           ("딸기 모종", "모종", 2500), ("퇴비 20kg", "비료", 4500), ("요소 비료 20kg", "비료", 12000),
           ("모종삽", "도구", 3000), ("물뿌리개", "도구", 8500)]


def draw(d):
    top = 32.2
    best = {}
    for _, kind, price in PRODUCT:
        best[kind] = max(best.get(kind, 0), price)
    keep = [i for i, (_, k, v) in enumerate(PRODUCT) if v == best[k]]
    drop = [i for i in range(len(PRODUCT)) if i not in keep]
    ys = table(d, 1, top, "product p", ("name", "kind", "price"),
               [(n, k, str(v)) for n, k, v in PRODUCT], (15, 8, 9), dim=drop)
    ty = table(d, 47, top - 8.75, "괄호 안의 결과 t", ("kind", "max_price"),
               [(k, str(v)) for k, v in best.items()], (8, 11), fill="purple")
    ry = table(d, 76, top - 8.75, "결과", ("kind", "name"),
               [(PRODUCT[i][1], PRODUCT[i][0]) for i in keep], (8, 15))
    row = {k: ty[i] for i, k in enumerate(best)}
    for n, i in enumerate(keep):
        d.arrow(35.2, ys[i], 46.7, row[PRODUCT[i][1]], lw=1.7)
        badge(d, 35.6, ys[i], n + 1)
        d.arrow(66.4, ty[n], 75.7, ry[n], lw=1.2, color=d.P["edge"])


diagram("20-once", draw, w=10, h=3.5, xmax=100, ymax=35)
