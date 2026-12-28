"""26장 2절: UPDATE 한 문장이 네 행을 바꾸면 트리거가 네 번 돌아 기록도 네 행이 남는 모습 (light/dark PNG)."""
from _common import badge, diagram, table

PRODUCT = [("1", "토마토 모종", "1200", "1320"), ("2", "고추 모종", "1500", "1650"),
           ("3", "상추 모종", "800", "880"), ("4", "딸기 모종", "2500", "2750"),
           ("5", "퇴비 20kg", "4500", "")]
LOG = [("1", "1", "1200", "1320"), ("2", "2", "1500", "1650"),
       ("3", "3", "800", "880"), ("4", "4", "2500", "2750")]


def draw(d):
    P = d.P
    top = 23.2
    py = table(d, 1, top, "product", ("id", "name", "OLD.price", "NEW.price"), PRODUCT, (5, 13, 9.5, 10), dim=(4,))
    ly = table(d, 65.4, top, "price_log", ("id", "product_id", "old_price", "new_price"), LOG, (5, 10, 9.3, 9.7))

    # 가운데: 행마다 한 번씩 지나가는 트리거
    x0, x1 = 45.2, 57.2
    d.box(x0, ly[3] - 2.1, x1 - x0, ly[0] - ly[3] + 4.2, P["purple"])
    d.text((x0 + x1) / 2, (ly[0] + ly[3]) / 2, "트리거\n\n바뀐 행마다\n한 번", size=10)
    for n in range(4):
        d.arrow(38.8, py[n], x0 - 0.2, py[n], lw=1.6)
        d.arrow(x1 + 0.4, ly[n], 65.2, ly[n], lw=1.6)
        badge(d, 40.4, py[n], n + 1)


diagram("26-trigger-rows", draw, w=10, h=2.65, xmax=100, ymax=26.5)
