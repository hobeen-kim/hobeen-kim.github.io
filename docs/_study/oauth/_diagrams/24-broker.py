"""CH24 3절 새싹농장 인가 서버가 가운데 서서 앱에는 OIDC로, 바깥에는 저마다의 말로 이야기한다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.text(13, 40.6, "새싹농장 회사의 앱", size=11)
    d.text(87, 40.6, "바깥의 로그인 서버", size=11)
    for y, name in ((29, "새싹농장 웹"), (16, "밭 통계 사이트"), (3, "새싹농장 앱")):
        d.box(2, y, 22, 8, P["blue"])
        d.text(13, y + 4, name, size=11)
        d.arrow(24.8, y + 4, 37.2, 20 + (y - 16) * 0.35, style="<|-|>")
    d.text(31, 33.6, "OIDC", size=10.5, color=P["accent"])
    d.box(38, 6, 24, 28, P["purple"])
    d.text(50, 28.8, "새싹농장 인가 서버", size=11.5)
    d.box(40.5, 10, 19, 12.5, P["chip"])
    d.text(50, 18.8, "연결 기록", size=10, color=P["dim"])
    d.text(50, 14.2, "조합의 G-ab3c…\n= 새싹농장의 민지", size=9.5)
    for y, name, how, color in ((25, "초록영농조합\n로그인 서버", "SAML", "violet"), (5, "카카오", "OIDC", "accent")):
        d.box(76, y, 22, 10, P["purple"])
        d.text(87, y + 5, name, size=11)
        d.arrow(62.8, 20 + (y - 15) * 0.45, 75.2, y + 5, style="<|-|>", color=P[color])
        d.text(69, y + (8.4 if y > 15 else 1.4), how, size=10.5, color=P[color])


diagram("24-broker", draw, w=10.5, h=4.5, ymax=43)
