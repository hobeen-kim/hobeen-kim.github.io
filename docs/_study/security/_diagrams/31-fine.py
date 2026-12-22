"""CH33 3절 개인정보가 새었을 때 과징금이 정해지는 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    y, h = 15.4, 8.0
    d.box(1.5, y, 17, h, P["gray"])
    d.text(10, y + h / 2, "개인정보가\n새었다", size=10.8)
    d.box(27, y, 21, h, P["bg"], ec=P["accent"], lw=1.8)
    d.text(37.5, y + h / 2, "필요한 안전조치를\n다했나?", size=10.8)
    d.box(58, y, 17, h, P["brown"])
    d.text(66.5, y + h / 2, "전체 매출액의\n3%까지", size=10.8)
    d.box(83, y, 15.5, h, P["brown"], ec=P["orange"], lw=1.8)
    d.text(90.75, y + h / 2, "10%까지", size=10.8)
    d.arrow(19.1, y + h / 2, 26.4, y + h / 2)
    d.arrow(48.6, y + h / 2, 57.4, y + h / 2, color=P["orange"])
    d.text(53, y + h / 2 + 1.8, "아니다", size=9.6)
    d.arrow(75.6, y + h / 2, 82.4, y + h / 2, color=P["orange"])
    d.text(79, y + h + 2.0, "세 가지 무거운 경우", size=9.6)
    # 다했다면
    d.box(27, 2.2, 21, 6.0, P["green"])
    d.text(37.5, 5.2, "과징금을 매기지 않는다", size=10.4)
    d.arrow(37.5, y - 0.5, 37.5, 8.8)
    d.text(41.2, 11.9, "다했다", size=9.6)
    # 더하고 빼기
    d.box(58, 2.2, 40.5, 8.4, P["chip"])
    d.text(78.25, 8.3, "늘리는 것: 기한 안에 알리지 않고 퍼지게 둠", size=9.6)
    d.text(78.25, 4.6, "줄이는 것: 평소의 투자, 빠른 신고와 회복", size=9.6)
    d.ax.plot([66.5, 66.5], [y - 0.4, 11.0], color=P["edge"], lw=1.2)
    d.ax.plot([90.75, 90.75], [y - 0.4, 11.0], color=P["edge"], lw=1.2)


diagram("31-fine", draw, w=11.4, h=3.2, ymax=27.6)
