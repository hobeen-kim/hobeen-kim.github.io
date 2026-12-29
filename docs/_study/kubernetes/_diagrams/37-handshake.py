"""37장 4절: 네임스페이스를 건너는 두 자리와, 받는 쪽에 적는 두 허락 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 2, 34, 46, P["chip"])
    d.text(18, 44.6, "event 네임스페이스", size=10.5)
    d.box(56, 2, 43, 46, P["chip"])
    d.text(77.5, 44.6, "farm 네임스페이스", size=10.5)

    d.box(6, 23, 24, 11, P["green"])
    d.text(18, 28.5, "HTTPRoute event", size=10.5)
    d.box(6, 6, 24, 8, P["green"])
    d.text(18, 10, "event-web 서비스", size=10)
    d.arrow(18, 22.6, 18, 14.4)
    d.text(19.2, 18.4, "/  (같은 네임스페이스)", size=8.6, color=P["dim"], ha="left")

    d.box(60, 28, 35, 13, P["green"])
    d.text(77.5, 37.6, "Gateway farm", size=10.5)
    d.box(62, 29.4, 31, 5.4, P["bg"], ec=P["accent"], lw=2)
    d.text(77.5, 32.1, "allowedRoutes: farm, event", size=9)

    d.box(60, 6, 35, 16, P["green"])
    d.text(77.5, 18.6, "farm-api 서비스", size=10.5)
    d.box(62, 7.6, 31, 7.6, P["bg"], ec=P["accent"], lw=2)
    d.text(77.5, 11.4, "ReferenceGrant:\nevent의 HTTPRoute", size=9)

    d.arrow(30.4, 30.8, 59.6, 34.2, color=P["violet"])
    d.text(45, 35.6, "문에 붙는다", size=9.5)
    d.arrow(30.4, 26, 59.6, 14.4, color=P["violet"])
    d.text(46.6, 16, "/fields를 보낸다", size=9.5)


diagram("37-handshake", draw, w=11.5, h=5.4, ymax=50)
