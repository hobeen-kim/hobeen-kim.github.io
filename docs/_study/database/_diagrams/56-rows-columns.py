"""56장 2절: 행을 나누는 수평 분할과 컬럼을 나누는 수직 분할 (light/dark PNG)."""
from _common import ROW_H, diagram, table

VISIT = [("1", "2026-11-02"), ("2", "2026-11-19"), ("3", "2026-11-30"), ("4", "2026-12-05"), ("5", "2026-12-24")]
PRODUCT = [("1", "토마토 모종", "1200", "물은 아침에 …"), ("2", "고추 모종", "1500", "지주를 먼저 …"),
           ("3", "상추 모종", "800", "그늘에서 …")]


def draw(d):
    P = d.P
    top = 23.2
    d.text(1, 32.4, "행을 나누기: 수평 분할", size=11.5, ha="left")
    d.text(49, 32.4, "컬럼을 나누기: 수직 분할", size=11.5, ha="left")

    # 왼쪽: 날짜로 갈라 두 조각
    table(d, 1, top + 1.8, "visit_log", ("id", "visited_at"), VISIT, (5, 13))
    d.arrow(20, 12.6, 25, 12.6)
    table(d, 26, top + 3.6, "11월", ("id", "visited_at"), VISIT[:3], (5, 13))
    table(d, 26, top - 14.6, "12월", ("id", "visited_at"), VISIT[3:], (5, 13))

    # 오른쪽: 긴 컬럼만 떼어 낸 두 테이블
    wide = {(r, 3): "brown" for r in range(3)}
    table(d, 49, top + 3.6, "product", ("id", "name", "price", "guide"), PRODUCT, (5, 13, 8, 23), marks=wide)
    d.arrow(60, 11.7, 60, 7.6)
    d.arrow(86.5, 11.7, 86.5, 7.6)
    table(d, 49, 3.6, "product", ("id", "name", "price"), [r[:3] for r in PRODUCT], (5, 13, 8))
    table(d, 77.6, 3.6, "product_guide", ("product_id", "guide"), [(r[0], r[3]) for r in PRODUCT], (9, 12.6),
          marks={(r, 1): "brown" for r in range(3)})
    d.ax.plot([46.4, 46.4], [-11.6, 33.6], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)


def shifted(d):
    d.ax.set_ylim(-12.4, 34.4)
    draw(d)


diagram("56-rows-columns", shifted, w=10, h=4.68, xmax=100, ymax=46.8)
