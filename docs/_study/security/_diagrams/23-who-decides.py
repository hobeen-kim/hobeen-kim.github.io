"""에이전트에게 일을 맡길 때 묻는 두 물음과 그 답에 따른 처리 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    h = 6.8
    top = 17.2
    mid = top + h / 2
    d.box(1.5, top, 17, h, P["gray"])
    d.text(10, mid, "비서에게\n맡길 일", size=10.8)
    d.box(29, top, 19, h, P["purple"])
    d.text(38.5, mid, "비서에게\n꼭 필요한가?", size=10.8)
    d.box(59.5, top, 19, h, P["purple"])
    d.text(69, mid, "되돌릴 수\n있나?", size=10.8)
    d.arrow(19, mid, 28.4, mid)
    d.arrow(48.5, mid, 58.9, mid)
    d.text(53.7, mid + 1.9, "예", size=10)

    low = 1.6
    lmid = low + h / 2
    d.box(29, low, 19, h, P["bg"], ec=P["accent"], lw=2)
    d.text(38.5, lmid, "도구를\n주지 않는다", size=10.6)
    d.box(59.5, low, 19, h, P["bg"], ec=P["accent"], lw=2)
    d.text(69, lmid, "사람이\n확인한다", size=10.6)
    d.box(84.5, top, 14, h, P["bg"], ec=P["accent"], lw=2)
    d.text(91.5, mid, "바로 하고\n남긴다", size=10.6)
    d.arrow(38.5, top - 0.5, 38.5, low + h + 0.6)
    d.text(40, 12.8, "아니오", size=10, ha="left")
    d.arrow(69, top - 0.5, 69, low + h + 0.6)
    d.text(70.5, 12.8, "아니오", size=10, ha="left")
    d.arrow(79, mid, 83.9, mid)
    d.text(81.3, mid + 1.9, "예", size=10)


diagram("23-who-decides", draw, w=10, h=2.7, ymax=26)
