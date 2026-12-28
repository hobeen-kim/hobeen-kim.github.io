"""61장 4절: 화면 앞의 사람은 앱까지만 알려지고 데이터베이스에는 앱의 계정만 남는다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    for y, s in ((18.6, "하은\n10.0.9.21"), (10.4, "준호\n10.0.9.34")):
        d.box(1, y, 15, 6.2, P["gray"])
        d.text(8.5, y + 3.1, s, size=10)
    d.box(36, 13.0, 15, 9.2, P["gray"])
    d.text(43.5, 17.6, "관리 화면\n(앱)", size=10.5)
    d.box(80, 13.0, 18, 9.2, P["purple"])
    d.text(89, 17.6, "데이터베이스", size=10.5)
    d.arrow(16.4, 21.7, 35.6, 18.8)
    d.arrow(16.4, 13.5, 35.6, 16.4)
    d.text(26, 23.0, "저마다 로그인", size=9.5, color=P["dim"])
    d.arrow(51.4, 17.6, 79.6, 17.6)
    d.text(65.5, 19.4, "모두 shop_app으로 접속", size=9.5, color=P["dim"])

    d.box(27, 1.2, 33, 7.4, P["chip"])
    d.text(43.5, 6.6, "앱이 아는 것", size=9.5, color=P["dim"])
    d.text(43.5, 3.5, "하은이 1042번의 연락처를 봤다", size=10)
    d.box(65, 1.2, 33, 7.4, P["chip"])
    d.text(81.5, 6.6, "데이터베이스가 아는 것", size=9.5, color=P["dim"])
    d.text(81.5, 3.5, "shop_app이 1042번 행을 읽었다", size=10)
    d.path([(43.5, 12.8), (43.5, 8.9)], color=P["edge"])
    d.path([(89, 12.8), (89, 8.9)], color=P["edge"])


diagram("61-who-saw", draw, w=10, h=2.65, xmax=100, ymax=26.5)
