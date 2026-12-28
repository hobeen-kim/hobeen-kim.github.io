"""65장 4절: 원본 스무 줄이 규칙과 목록을 거쳐 주문 테이블까지 가는 길. 줄의 수가 어디서도 사라지지 않는다."""
from _common import badge, diagram


def draw(d):
    P = d.P

    def node(x, y, w, name, sub, fill):
        d.box(x, y, w, 9, P[fill])
        d.text(x + w / 2, y + 6, name, size=11)
        d.text(x + w / 2, y + 2.9, sub, size=9.5, color=P["dim"])

    node(1, 24, 15, "엑셀 파일", "20줄", "gray")
    node(25, 24, 16, "order_raw", "20줄, 모두 글자", "blue")
    node(54, 24, 17, "order_ready", "15줄 + 2줄", "blue")
    node(83, 24, 16, "orders, order_item", "주문 13건, 상품 17행", "blue")
    node(39.5, 4, 17, "order_error", "5줄", "blue")
    node(69, 4, 16, "소라가 묻는다", "4줄", "gray")

    d.arrow(16.4, 28.5, 24.6, 28.5)
    badge(d, 17.6, 28.5, 1)
    d.text(20.6, 30.6, "꺼내기", size=9.5, color=P["dim"])
    d.arrow(41.4, 28.5, 53.6, 28.5)
    badge(d, 42.6, 28.5, 2)
    d.text(47.6, 30.6, "규칙으로 고치기", size=9.5, color=P["dim"])
    d.arrow(71.4, 28.5, 82.6, 28.5)
    badge(d, 72.6, 28.5, 5)
    d.text(77.2, 30.6, "넣기", size=9.5, color=P["dim"])

    d.path([(33, 23.6), (33, 8.5), (39.1, 8.5)], color=P["orange"])
    badge(d, 33, 21.6, 3)
    d.text(31.6, 13.6, "규칙으로\n못 고친 줄", size=9.5, color=P["dim"], ha="right")
    d.arrow(56.9, 8.5, 68.6, 8.5, color=P["orange"])
    d.path([(77, 13.4), (77, 18.6), (62.5, 18.6), (62.5, 23.4)])
    badge(d, 77, 15.0, 4)
    d.text(69.8, 20.2, "답을 들은 2줄", size=9.5, color=P["dim"])


diagram("65-pipeline", draw, w=11, h=4.0, xmax=100, ymax=36.4)
