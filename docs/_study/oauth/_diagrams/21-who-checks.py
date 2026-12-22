"""CH21 1절 OAuth만으로 붙일 때와 OIDC로 붙일 때 우리 서버가 스스로 확인하는 것 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def panel(x, title, given, color):
        d.box(x, 1.6, 46, 45, P["chip"])
        d.text(x + 23, 43.4, title, size=11.5)
        d.box(x + 3, 31, 13, 7.2, P["purple"])
        d.text(x + 9.5, 34.6, "카카오", size=10.5)
        d.box(x + 30, 31, 13, 7.2, P["blue"])
        d.text(x + 36.5, 34.6, "새싹농장\n웹", size=10.5)
        d.arrow(x + 16.8, 34.6, x + 29.2, 34.6, color=color)
        d.text(x + 23, 37.6, given, size=9.8)

    def row(x, y, name, ask, ec):
        d.box(x + 4, y, 38, 4.6, P["bg"], ec=ec)
        d.text(x + 6, y + 2.3, name, size=10, ha="left")
        d.text(x + 14.5, y + 2.3, ask, size=10, ha="left")

    panel(2, "OAuth만으로 붙일 때", "액세스 토큰", P["orange"])
    d.box(6, 13.6, 38, 11, P["bg"], ec=P["orange"], lw=1.6)
    d.text(25, 19.1, "액세스 토큰으로 사용자 정보를 부르고\n돌아온 답을 그대로 믿는다", size=10.3)
    d.text(25, 7.4, "누구인지를 스스로 확인할 길이 없다", size=10, color=P["dim"])

    panel(52, "OIDC로 붙일 때", "액세스 토큰\nID 토큰", P["accent"])
    row(52, 24, "서명", "카카오가 만든 것인가", P["accent"])
    row(52, 18.4, "iss", "내가 믿는 발급자인가", P["accent"])
    row(52, 12.8, "aud", "우리 앱에 내준 것인가", P["accent"])
    row(52, 7.2, "nonce", "방금 시작한 로그인의 것인가", P["accent"])
    d.text(75, 4.2, "네 가지를 우리 서버가 스스로 확인한다", size=10, color=P["dim"])


diagram("21-who-checks", draw, w=10.5, h=4.9, ymax=48)
