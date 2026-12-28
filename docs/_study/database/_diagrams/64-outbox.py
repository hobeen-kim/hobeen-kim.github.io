"""64장 4절: 주문과 보낼 메시지를 한 트랜잭션으로 적고, 로그를 따라가 적립금 서비스에 전하는 길 (light/dark PNG)."""
from _common import badge, diagram


def draw(d):
    P = d.P
    # 주문 DB
    d.box(17, 3, 32, 33, P["chip"])
    d.text(33, 33.4, "주문 DB", size=10.5, color=P["dim"])
    d.box(19, 16, 28, 14.6, P["bg"], ec=P["accent"], lw=1.8)
    d.text(33, 28.2, "한 트랜잭션", size=9.5, color=P["accent"])
    d.box(20.6, 18, 11.6, 7.4, P["blue"])
    d.text(26.4, 21.7, "orders", size=10.5)
    d.box(33.8, 18, 11.6, 7.4, P["blue"])
    d.text(39.6, 21.7, "outbox", size=10.5)
    d.box(20.6, 5.4, 24.8, 6, P["brown"])
    d.text(33, 8.4, "바이너리 로그", size=10.5)
    d.arrow(33, 15.6, 33, 11.8, color=P["edge"])

    d.box(1, 18, 11, 7.4, P["gray"])
    d.text(6.5, 21.7, "주문 앱", size=10.5)
    d.arrow(12.4, 21.7, 18.6, 21.7)
    badge(d, 13.4, 21.7, 1)

    # 전하는 길
    d.box(56, 5, 14, 7, P["gray"])
    d.text(63, 8.5, "CDC 도구", size=10.5)
    d.arrow(45.8, 8.4, 55.6, 8.4)
    badge(d, 47.6, 8.4, 2)
    d.arrow(63, 12.4, 63, 18)
    badge(d, 63, 13.6, 3)
    d.box(56, 18.4, 14, 7, P["gray"])
    d.text(63, 21.9, "메시지\n브로커", size=10.5)
    d.arrow(70.4, 21.9, 77.6, 21.9)
    badge(d, 71.8, 21.9, 4)

    # 적립금 DB
    d.box(78, 3, 31, 33, P["chip"])
    d.text(93.5, 33.4, "적립금 DB", size=10.5, color=P["dim"])
    d.box(80, 8.4, 27, 22.2, P["bg"], ec=P["accent"], lw=1.8)
    d.text(93.5, 28.2, "한 트랜잭션", size=9.5, color=P["accent"])
    d.box(82, 19, 23, 6.4, P["blue"])
    d.text(93.5, 22.1, "point_log", size=10.5)
    d.box(82, 10.6, 23, 6.4, P["blue"])
    d.text(93.5, 13.7, "point_account", size=10.5)


diagram("64-outbox", draw, w=11.0, h=3.8, xmax=110, ymax=38)
