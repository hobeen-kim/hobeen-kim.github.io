"""8장 1절: 온도 하나가 센서에서 화면까지 가는 길. 점선은 끊길 수 있는 곳이다."""
from _common import diagram


def draw(d):
    P = d.P

    def node(x, y, w, h, label, color, size=11.5):
        d.box(x, y, w, h, P[color])
        d.text(x + w / 2, y + h / 2, label, size=size)

    mid = 18
    node(1, mid - 4.5, 13, 9, "온도 센서\n(2동)", "blue")
    node(25.5, mid - 8, 16, 16, "", "blue")
    d.text(33.5, mid + 4.4, "게이트웨이", size=11.5)
    node(27.8, mid - 5.8, 11.4, 6, "디스크", "chip", size=10.5)

    d.box(56, 1.5, 28.5, 33, P["chip"])
    d.text(70.2, 31.8, "새싹농장의 서버", size=11, color=P["dim"])
    node(58.5, mid - 4.5, 10.5, 9, "브로커", "purple")
    node(75, 22.5, 7, 6, "기록", "purple", size=10.5)
    node(75, 7.5, 7, 6, "알림", "purple", size=10.5)
    node(89.5, 23.5, 9.5, 8, "민지의\n화면", "gray", size=10.5)
    node(89.5, 4.5, 9.5, 8, "준호의\n화면", "gray", size=10.5)

    d.arrow(14.2, mid, 25.3, mid, ls="--")
    d.text(19.7, mid + 2.9, "8.0", size=13, weight="bold")
    d.text(19.7, mid - 2.8, "무선", size=10, color=P["dim"])
    d.arrow(41.7, mid, 58.3, mid, ls="--")
    d.text(48.7, mid + 7.2, "어디의 무엇\n언제\n몇 번째\n8.0", size=11)
    d.text(48.7, mid - 2.8, "인터넷", size=10, color=P["dim"])

    d.path([(69.2, mid + 2.4), (72, mid + 2.4), (72, 25.5), (74.8, 25.5)], lw=1.5)
    d.path([(69.2, mid - 2.4), (72, mid - 2.4), (72, 10.5), (74.8, 10.5)], lw=1.5)
    d.path([(69.2, mid), (87, mid), (87, 27.5), (89.3, 27.5)], lw=1.5)
    d.path([(69.2, mid), (87, mid), (87, 8.5), (89.3, 8.5)], lw=1.5)


diagram("08-journey", draw, w=11.5, h=4.1, xmax=100, ymax=36)
