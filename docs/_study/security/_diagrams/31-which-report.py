"""CH33 1절 두 물음과 세 가지 할 일: 침해사고 신고, 유출 신고, 이용자에게 알림 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 시작
    d.box(1.5, 13.6, 14.5, 8.2, P["blue"])
    d.text(8.75, 17.7, "사고를 알았다", size=11, weight="bold")
    # 물음 둘
    for y, q in ((23.6, "공격을 받아\n난 일인가?"), (6.2, "개인정보가 걸렸나?\n그럴 수 있나?")):
        d.box(26, y, 20, 8.2, P["bg"], ec=P["accent"], lw=1.7)
        d.text(36, y + 4.1, q, size=10.6)
    d.arrow(16.6, 19.4, 25.4, 26.6)
    d.arrow(16.6, 16.0, 25.4, 11.4)

    def out(y, head, when, who, color):
        d.box(70, y, 28.5, 9.4, P[color])
        d.text(84.25, y + 6.9, head, size=11, weight="bold")
        d.text(84.25, y + 2.9, when + "\n" + who, size=9.8)

    out(23.0, "침해사고 신고", "안 때부터 24시간", "과기정통부 또는 KISA", "chip")
    out(11.6, "개인정보 유출 신고", "안 때부터 72시간", "개인정보위 또는 KISA", "chip")
    out(0.8, "이용자에게 알림", "안 때부터 72시간", "해당하는 사람마다", "gray")
    # 화살표
    d.arrow(46.6, 27.7, 69.3, 27.7)
    d.text(58, 29.3, "그렇다", size=9.6)
    d.arrow(46.6, 11.8, 69.3, 16.3)
    d.text(57.4, 18.9, "공격이면 한 명이어도\n실수면 1천 명부터, 민감한 정보는 한 명도", size=9.0)
    d.arrow(46.6, 8.8, 69.3, 5.5)
    d.text(57.4, 4.6, "언제나", size=9.6)


diagram("31-which-report", draw, w=11.4, h=3.9, ymax=33.6)
