"""37장 3절: 라우트가 요청을 두 서비스에 90과 10으로 나누고, 머리말이 있으면 새 판으로만 보낸다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 30, 12, 9, P["gray"])
    d.text(7, 34.5, "손님", size=10.5)
    d.box(1, 9, 12, 9, P["gray"])
    d.text(7, 13.5, "개발자", size=10.5)

    d.box(32, 6, 21, 36, P["chip"])
    d.text(42.5, 38.8, "HTTPRoute farm-web", size=10)
    d.box(34, 27.5, 17, 8.5, P["green"])
    d.text(42.5, 31.8, "/api", size=10)
    d.box(34, 9, 17, 9.5, P["green"])
    d.text(42.5, 13.8, "/api 그리고\nx-canary: yes", size=9.5)
    d.arrow(13.4, 34, 33.6, 32.2)
    d.text(23, 35.4, "/api/fields", size=9, color=P["dim"])
    d.arrow(13.4, 13.6, 33.6, 13.6)
    d.text(23, 17, "/api/fields\nx-canary: yes", size=9, color=P["dim"])

    for y, name in ((33, "farm-api\n파드 셋, 2.0"), (9, "farm-api-canary\n파드 하나, 2.1")):
        d.box(79, y - 1, 20, 11, P["blue"])
        d.text(89, y + 4.5, name, size=10)
    d.arrow(51.4, 33, 78.6, 38.5, lw=3.4)
    d.text(64, 38.6, "weight 90", size=9.5)
    d.arrow(51.4, 29.8, 78.6, 17.4, lw=1.2)
    d.text(68, 25.6, "weight 10", size=9.5, ha="left")
    d.arrow(51.4, 13, 78.6, 12.4)
    d.text(65, 9.6, "늘 새 판으로", size=9, color=P["dim"])


diagram("37-split", draw, w=11, h=5, ymax=46)
