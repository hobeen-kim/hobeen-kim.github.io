"""25장 1절: 뷰의 이름을 부르면 저장해 둔 쿼리를 꺼내 그때 테이블을 읽어 답하는 모습 (light/dark PNG)."""
from _common import diagram, badge

ASK = "SELECT month, sales\nFROM monthly_sales\nWHERE month >= '2026-10'"
DEF = ("SELECT DATE_FORMAT(…) AS month,\n  SUM(i.qty * i.price) AS sales\nFROM orders o\n"
       "JOIN order_item i ON …\nWHERE o.status <> 'canceled'\nGROUP BY month")


def draw(d):
    P, ax = d.P, d.ax

    def code(x, y, s):
        ax.text(x, y, s, fontsize=9.5, color=P["text"], ha="left", va="center", linespacing=1.55, zorder=6)

    # 보낸 쿼리
    d.box(1.5, 13.6, 25, 9.6, P["gray"])
    d.text(1.8, 25.2, "보낸 쿼리", size=10.5, ha="left")
    code(3.2, 18.4, ASK)
    # 데이터베이스와 그 안의 뷰
    d.box(37, 2.0, 61.5, 25.6, P["chip"])
    d.text(39, 25.2, "데이터베이스", size=10.5, ha="left")
    d.box(39.5, 5.2, 31, 17.6, P["purple"])
    d.text(41, 21.2, "monthly_sales: 저장된 쿼리", size=10, ha="left", weight="bold")
    code(41, 12.7, DEF)
    # 테이블
    d.box(83, 15.4, 13, 6.2, P["blue"])
    d.text(89.5, 18.5, "orders", size=10.5)
    d.box(83, 6.4, 13, 6.2, P["blue"])
    d.text(89.5, 9.5, "order_item", size=10.5)

    d.arrow(26.8, 19.6, 39.2, 19.6)
    badge(d, 31.8, 19.6, 1)
    d.path([(70.8, 14.0), (77, 14.0), (77, 18.5), (82.7, 18.5)])
    d.path([(70.8, 14.0), (77, 14.0), (77, 9.5), (82.7, 9.5)])
    badge(d, 74, 14.0, 2)
    # 결과
    d.box(1.5, 3.2, 25, 6.0, P["blue"])
    d.text(14, 6.2, "결과 세 행", size=10.5)
    d.arrow(39.2, 7.4, 26.8, 7.4)
    badge(d, 33.8, 7.4, 3)


diagram("25-view-expand", draw, w=10, h=2.95, xmax=100, ymax=29.5)
