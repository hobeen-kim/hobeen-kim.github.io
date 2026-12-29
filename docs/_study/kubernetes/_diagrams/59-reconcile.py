"""59장 2절: reconcile은 이름 하나를 받아 세 가지를 차례로 묻고, 어긋난 것만 맞춘다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 21, 12, 10, P["gray"])
    d.text(7, 26, "이름\nfront", size=10.2)
    qs = [(19, "부탁이\n있는가"), (44, "report-front-2가\n있는가"), (69, "적힌 상태가\n본 것과 같은가")]
    for x, q in qs:
        d.box(x, 21, 18, 10, P["purple"])
        d.text(x + 9, 26, q, size=10)
    d.arrow(13.6, 26, 18.4, 26)
    d.arrow(37.6, 26, 43.4, 26)
    d.text(40.5, 28.2, "예", size=9.4, color=P["dim"])
    d.arrow(62.6, 26, 68.4, 26)
    d.text(65.5, 28.2, "예", size=9.4, color=P["dim"])
    d.box(92, 21, 7.5, 10, P["gray"])
    d.text(95.7, 26, "끝", size=10.5)
    d.arrow(87.6, 26, 91.4, 26)
    d.text(89.5, 28.2, "예", size=9.4, color=P["dim"])

    # 아니요: 아래로
    d.box(44, 4, 18, 9, P["blue"])
    d.text(53, 8.5, "잡을 만든다", size=10.2)
    d.arrow(53, 20.6, 53, 13.6)
    d.text(56.6, 17.1, "아니요", size=9.4, color=P["dim"])
    d.path([(62.6, 8.5), (66, 8.5), (66, 23), (68.4, 23)])
    d.box(69, 4, 18, 9, P["blue"])
    d.text(78, 8.5, "상태를 적는다", size=10.2)
    d.arrow(78, 20.6, 78, 13.6)
    d.text(81.6, 17.1, "아니요", size=9.4, color=P["dim"])
    d.path([(87.6, 8.5), (95.7, 8.5), (95.7, 20.6)])
    # 부탁이 없으면 바로 끝
    d.path([(28, 31.4), (28, 38), (95.7, 38), (95.7, 31.6)])
    d.text(61.8, 40, "아니요: 할 일이 없다", size=9.4, color=P["dim"])


diagram("59-reconcile", draw, w=11.5, h=4.6, ymax=42)
