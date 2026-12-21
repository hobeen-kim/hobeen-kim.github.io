"""Part 8 정리: 같은 값을 두 문서가 정의할 때 찾는 순서 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 13, 20, 10, P["gray"])
    d.text(12, 18, "엔진, 변속기의\n값이나 메시지", size=11)
    d.arrow(22, 18, 30, 18)
    d.box(30, 12, 25, 12, P["chip"], ec=P["accent"], lw=1.8)
    d.text(42.5, 18, "ISO 11783-7에\n정의가 있나?", size=11.5, weight="bold")
    d.arrow(55, 21, 66, 28)
    d.text(59, 27.6, "있다", size=10, color=P["accent"])
    d.arrow(55, 15, 66, 8)
    d.text(59, 8.4, "없다", size=10, color=P["accent"])
    d.box(66, 23.5, 32, 10, P["green"])
    d.text(82, 28.5, "ISO 11783-7대로 읽는다\n예: 바퀴 속도 (65096)", size=10.5)
    d.box(66, 2.5, 32, 10, P["blue"])
    d.text(82, 7.5, "SAE J1939대로 읽는다\n예: 엔진 회전수 (61444)", size=10.5)


diagram("appendix-part08-order", draw, w=11, h=4.0, xmax=100, ymax=36)
