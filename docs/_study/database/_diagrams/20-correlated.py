"""20장 4절: 상품을 한 행씩 들고 서브쿼리를 다시 돌려, 제 종류의 최고가와 값이 같은 행만 남기는 모습 (light/dark PNG)."""
from _common import badge, diagram, table

PRODUCT = [("토마토 모종", "모종", 1200), ("고추 모종", "모종", 1500), ("상추 모종", "모종", 800),
           ("딸기 모종", "모종", 2500), ("퇴비 20kg", "비료", 4500), ("요소 비료 20kg", "비료", 12000),
           ("모종삽", "도구", 3000), ("물뿌리개", "도구", 8500)]


def draw(d):
    P = d.P
    top = 32.2
    best = {}
    for _, kind, price in PRODUCT:
        best[kind] = max(best.get(kind, 0), price)
    keep = [i for i, (_, k, v) in enumerate(PRODUCT) if v == best[k]]
    drop = [i for i in range(len(PRODUCT)) if i not in keep]

    ys = table(d, 1, top, "바깥 쿼리가 든 상품 p", ("name", "kind", "price"),
               [(n, k, str(v)) for n, k, v in PRODUCT], (15, 8, 9))
    table(d, 46, top, "서브쿼리가 읽은 것과 답", ("p2.kind = p.kind", "MAX(p2.price)"),
          [(k, str(best[k])) for _, k, _ in PRODUCT], (15, 13), fill="purple")
    table(d, 86, top, "price와 같은가", ("결과",),
          [("남는다",) if i in keep else ("빠진다",) for i in range(len(PRODUCT))], (12,), dim=drop)
    for i, y in enumerate(ys):
        d.arrow(35.2, y, 45.7, y, lw=1.7)
        badge(d, 35.6, y, i + 1)
        d.arrow(74.4, y, 85.7, y, lw=1.2, color=P["edge"])


diagram("20-correlated", draw, w=10, h=3.5, xmax=100, ymax=35)
