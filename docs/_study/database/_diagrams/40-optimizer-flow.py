"""40장 1절: 쿼리 하나가 옵티마이저에서 길 하나로 정해져 실행되는 흐름 (light/dark PNG).

비용은 1042번 회원의 주문을 찾는 쿼리로 MySQL 8.4가 셈한 값이다(Last_query_cost). 청록이 고른 길이다.
"""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 12, 15, 10, P["gray"])
    d.text(8.5, 17, "쿼리\n(무엇이 필요한지)", size=10.5)
    d.box(21, 12, 12, 10, P["purple"])
    d.text(27, 17, "문법\n살피기", size=10.5)

    d.box(38, 2.5, 39, 29, P["chip"], ec=P["edge"])
    d.text(57.5, 28.6, "옵티마이저", size=11)
    d.box(41, 16.5, 33, 8.4, P["purple"], ec=P["accent"], lw=2.6)
    d.text(57.5, 20.7, "idx_member_ordered로 21건\n비용 7.35", size=10)
    d.box(41, 5, 33, 8.4, P["purple"])
    d.text(57.5, 9.2, "테이블을 처음부터 끝까지\n비용 100,642", size=10)

    d.box(82, 16.2, 16, 9, P["purple"])
    d.text(90, 20.7, "실행", size=10.5)
    d.box(82, 3, 16, 7.4, P["blue"])
    d.text(90, 6.7, "답 21행", size=10.5)

    d.arrow(16.4, 17, 20.6, 17, color=P["edge"])
    d.arrow(33.4, 17, 37.6, 17, color=P["edge"])
    d.arrow(74.6, 20.7, 81.6, 20.7, lw=2.4)
    d.arrow(90, 15.8, 90, 10.8, lw=2.4)

    d.box(45, 36, 25, 6.4, P["chip"])
    d.text(57.5, 39.2, "통계 (몇 행이 나올까)", size=10.5)
    d.arrow(57.5, 35.6, 57.5, 31.9, color=P["edge"])


diagram("40-optimizer-flow", draw, w=10, h=4.35, xmax=100, ymax=43.5)
