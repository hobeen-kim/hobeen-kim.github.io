"""3장 5절: 가격을 원본(MySQL)에서 고치면 캐시와 검색의 사본은 옮겨 적기 전까지 옛 값이다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, badge, diagram, table


def store(d, x, y, title, color, price, edge):
    """이름과 한 행짜리 테이블이 든 저장소. price 칸에 굵은 테두리를 두른다."""
    P = d.P
    d.box(x, y, 27, 13, P[color], lw=1.0)
    d.text(x + 2, y + 10.7, title, size=10.5, ha="left")
    table(d, x + 2, y + 8.8, "", ("name", "price"), [("토마토 모종", price)], (14, 9))
    d.ax.add_patch(Rectangle((x + 16, y + 8.8 - 2 * ROW_H), 9, ROW_H, fill=False, edgecolor=P[edge], lw=2.6, zorder=6))


def draw(d):
    P = d.P
    d.box(1, 11.5, 15, 7, P["gray"])
    d.text(8.5, 14.9, "소라의\n관리 화면", size=10)
    store(d, 33, 8.5, "MySQL (원본)", "purple", "1300", "accent")
    d.arrow(16.6, 15, 32.4, 15)
    badge(d, 18.6, 15, 1)
    d.text(25.4, 17.1, "가격을 고친다", size=9.5)

    store(d, 72, 16, "Redis (캐시)", "chip", "1300", "accent")
    d.path([(60.6, 18), (66, 18), (66, 22.5), (71.4, 22.5)])
    badge(d, 62.4, 18, 2)
    d.text(65.4, 24.7, "옮겨 적었다", size=9.5)

    store(d, 72, 1, "Elasticsearch (검색)", "chip", "1200", "orange")
    d.path([(60.6, 12), (66, 12), (66, 7.5), (71.4, 7.5)], color=P["orange"], ls="--")
    badge(d, 62.4, 12, 3)
    d.text(64.4, 5, "아직 못 옮겼다", size=9.5, color=P["orange"])


diagram("03-one-original", draw, w=10, h=3, xmax=100, ymax=30)
