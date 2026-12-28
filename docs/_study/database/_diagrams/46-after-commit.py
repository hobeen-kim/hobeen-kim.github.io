"""46장 2절: 커밋한 직후 메모리와 디스크에 적힌 적립금, 그리고 다시 켰을 때 데이터 파일과 로그로 되살린 값 (light/dark PNG)."""
from _common import badge, diagram


def draw(d):
    P = d.P
    d.box(1, 24.4, 62, 13, P["chip"])
    d.text(3, 35.2, "메모리", size=11, ha="left")
    d.box(17, 26.2, 25, 8.6, P["blue"], ec=P["orange"], lw=2.4)
    d.text(29.5, 30.5, "민지네 농장 45,000원\n초록영농조합 25,000원", size=10)
    d.text(44, 30.5, "전원이 나가면\n사라진다", size=10, color=P["orange"], ha="left")

    d.box(1, 1, 62, 17.6, P["gray"])
    d.text(3, 16.4, "디스크", size=11, ha="left")
    d.box(3, 2.8, 25, 11.0, P["blue"])
    d.text(15.5, 11.4, "데이터 파일", size=10, color=P["dim"])
    d.text(15.5, 6.6, "민지네 농장 50,000원\n초록영농조합 20,000원", size=10)
    d.box(32, 2.8, 29, 11.0, P["brown"])
    d.text(46.5, 11.4, "로그", size=10, color=P["dim"])
    d.text(46.5, 6.6, "1042번을 45,000으로\n1043번을 25,000으로, 커밋", size=10)

    d.box(74, 6.4, 25, 13.6, P["blue"], ec=P["accent"], lw=2.4)
    d.text(86.5, 17.2, "다시 켠 뒤", size=10, color=P["dim"])
    d.text(86.5, 11.6, "민지네 농장 45,000원\n초록영농조합 25,000원", size=10)

    d.path([(15.5, 14.0), (15.5, 21.6), (86.5, 21.6), (86.5, 20.3)], lw=2.0)
    badge(d, 68.5, 21.6, 1)
    d.text(68.5, 24.2, "파일을 읽고", size=10)
    d.arrow(61.3, 9.6, 73.7, 9.6, lw=2.0)
    badge(d, 68.0, 9.6, 2)
    d.text(68.0, 6.6, "로그대로\n다시 한다", size=10)


diagram("46-after-commit", draw, w=10, h=3.85, xmax=100, ymax=38.5)
