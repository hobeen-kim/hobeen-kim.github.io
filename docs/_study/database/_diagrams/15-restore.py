"""15장 2절: 번호가 같은 어제저녁의 기록을 옆에 놓고, 그 재고를 상품으로 옮겨 적는 UPDATE (light/dark PNG)."""
from _common import diagram, table

ROWS = [("1", "토마토 모종", "480"), ("2", "고추 모종", "300"), ("3", "상추 모종", "650"),
        ("4", "딸기 모종", "40"), ("5", "퇴비 20kg", "120")]


def draw(d):
    P, top = d.P, 23.4
    before = table(d, 1, top, "product (모두 750이 된 뒤)", ("id", "name", "stock"),
                   [(i, n, "750") for i, n, _ in ROWS], (5, 14, 8),
                   marks={(r, 2): "brown" for r in range(len(ROWS))})
    log = table(d, 39, top, "stock_log (어제저녁의 기록)", ("product_id", "stock"),
                [(i, s) for i, _, s in ROWS], (11, 9))
    after = table(d, 72, top, "product (고친 뒤)", ("id", "name", "stock"), ROWS, (5, 14, 8))
    for y in before:
        d.ax.plot([28.4, 38.6], [y, y], color=P["edge"], lw=1.2, ls=(0, (3, 3)), zorder=1)
    for y1, y2 in zip(log, after):
        d.arrow(59.4, y1, 71.7, y2, lw=1.7)
    d.text(33.5, top - 1.7, "번호가 같은 행", size=9.5, color=P["dim"])
    d.text(65.5, top - 1.7, "재고를 옮긴다", size=9.5, color=P["dim"])


diagram("15-restore", draw, w=10, h=2.62, xmax=100, ymax=26.2)
