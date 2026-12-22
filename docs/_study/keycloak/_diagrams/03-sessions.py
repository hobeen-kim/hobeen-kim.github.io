"""CH03 5절 사용자 세션 하나에 붙는 클라이언트 세션과 토큰 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 14, 17, 12, P["gray"])
    d.text(10.5, 20, "준호의 브라우저\n(Keycloak 쿠키)", size=10.2)
    d.box(27, 13, 20, 14, P["purple"])
    d.text(37, 20, "사용자 세션\n\"준호가 로그인했다\"", size=10.6)
    d.arrow(19.4, 20, 26.6, 20)
    for y, app, token in ((26, "새싹농장 웹", "새싹농장 웹이\n받은 토큰"), (4, "수확일지", "수확일지가\n받은 토큰")):
        d.box(55, y, 19, 11, P["blue"])
        d.text(64.5, y + 5.5, f"클라이언트 세션\n({app})", size=10.2)
        d.box(81, y + 1, 16.5, 9, P["green"])
        d.text(89.2, y + 5.5, token, size=10)
        d.arrow(74.4, y + 5.5, 80.6, y + 5.5)
    d.arrow(47.4, 22.5, 54.6, 31)
    d.arrow(47.4, 17.5, 54.6, 10)


diagram("03-sessions", draw, w=10, h=4.0, ymax=40)
