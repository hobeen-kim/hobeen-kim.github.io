"""CH23 2절 프로세스의 다섯 상태와 그 사이를 오가는 까닭 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 23, 12, 9, P["chip"])
    d.text(7, 27.5, "생성", size=12.5)
    d.box(24, 23, 16, 9, P["gray"])
    d.text(32, 27.5, "준비", size=13)
    d.box(61, 23, 16, 9, P["blue"], ec=P["accent"], lw=2.2)
    d.text(69, 27.5, "실행", size=13)
    d.box(87, 23, 12, 9, P["chip"])
    d.text(93, 27.5, "종료", size=12.5)
    d.box(42.5, 3, 16, 9, P["gray"])
    d.text(50.5, 7.5, "대기", size=13)

    d.arrow(13.4, 27.5, 23.6, 27.5)
    d.arrow(77.4, 27.5, 86.6, 27.5)
    d.arrow(40.4, 29.8, 60.6, 29.8)
    d.text(50.5, 32.6, "차례가 왔다(디스패치)", size=11.5)
    d.arrow(60.6, 25.2, 40.4, 25.2)
    d.text(50.5, 22.4, "시간을 다 썼다(타이머)", size=11.5)
    d.path([(69, 22.6), (69, 7.5), (59, 7.5)])
    d.text(70.5, 13.6, "디스크를 읽어 달라고\n부탁했다(블록)", size=11.5, ha="left")
    d.path([(42, 7.5), (32, 7.5), (32, 22.4)])
    d.text(30.5, 13.6, "다 읽었다는\n인터럽트가 왔다(깨움)", size=11.5, ha="right")


diagram("23-process-states", draw, w=11, h=4.0, ymax=36)
