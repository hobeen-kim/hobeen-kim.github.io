"""CH80 5절 사고가 나면 누가 누구에게 알리나 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 42


def draw(d):
    P = d.P
    d.box(40, 14.6, 20, 11.6, P["blue"])
    d.text(50, 22.4, "새싹농장", size=SIZE + 1, weight="bold")
    d.text(50, 18.2, "서비스를 운영하고\n개인정보를 맡은 회사", size=SIZE - 1)
    d.box(1, 14.6, 17, 11.6, P["gray"])
    d.text(9.5, 22.2, "고객", size=SIZE + 1, weight="bold")
    d.text(9.5, 18.2, "정보주체,\n서비스 이용자", size=SIZE - 1)
    d.arrow(39.4, 20.4, 18.6, 20.4)
    d.text(29, 23.4, "유출 통지", size=SIZE)
    d.text(29, 17.4, "침해사고 알림", size=SIZE)
    for y, who, sub, label in ((30.2, "과학기술정보통신부", "또는 한국인터넷진흥원", "침해사고 신고"),
                               (15.6, "개인정보 보호위원회", "또는 한국인터넷진흥원", "유출 신고"),
                               (1.0, "경찰", "", "수사 의뢰")):
        d.box(76, y, 23, 9.6, P["purple"])
        d.text(87.5, y + (6.4 if sub else 4.8), who, size=SIZE + 0.5, weight="bold")
        if sub:
            d.text(87.5, y + 2.9, sub, size=SIZE - 1)
        mid = y + 4.8
        if abs(mid - 20.4) < 0.5:
            d.arrow(60.6, 20.4, 75.4, 20.4)
        else:
            d.path([(66, 20.4), (66, mid), (75.4, mid)])
        d.text(70.6, mid + 2.0, label, size=SIZE)


diagram("80-who-reports", draw, w=11, h=YMAX * 0.11, ymax=YMAX)
