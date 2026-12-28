"""66장 1절: 주문을 받는 데이터베이스와 매출을 셈하는 창고를 나누고, 밤마다 옮겨 담는 구조."""
from _common import diagram


def draw(d):
    P = d.P

    def node(x, y, w, h, label, fill, ec=None, size=10.5):
        d.box(x, y, w, h, P[fill], ec=ec)
        d.text(x + w / 2, y + h / 2, label, size=size)

    node(1, 25, 13, 7, "손님과\n직원", "gray")
    node(24, 25, 18, 7, "주문 데이터베이스", "purple")
    node(24, 14, 18, 7, "적립금 데이터베이스", "purple")
    node(24, 3, 18, 7, "방문 기록 파일", "brown")
    node(62, 14, 18, 7, "매출 창고", "purple", ec=P["accent"])
    node(88, 14, 11, 7, "보고서를\n보는 사람", "gray")

    d.arrow(14.4, 28.5, 23.6, 28.5, color=P["edge"], style="<|-|>")
    d.text(19, 30.4, "주문", size=9.5, color=P["dim"])
    d.path([(42.4, 28.5), (52, 28.5), (52, 17.5), (61.6, 17.5)])
    d.arrow(42.4, 17.5, 61.6, 17.5)
    d.path([(42.4, 6.5), (52, 6.5), (52, 17.4)], head=False)
    d.text(57, 19.4, "밤마다", size=9.5, color=P["dim"])
    d.arrow(87.6, 17.5, 80.4, 17.5, color=P["edge"], style="<|-|>")
    d.text(84, 22.8, "무거운\n쿼리", size=9.5, color=P["dim"])


diagram("66-two-databases", draw, w=10.5, h=3.6, xmax=100, ymax=34.3)
