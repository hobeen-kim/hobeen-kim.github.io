"""CH05 4절 redirect URI와 Web origins가 저마다 지키는 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 2.5, 30, 33, P["chip"])
    d.text(17, 32.6, "민지의 브라우저", size=11.5)
    d.box(68, 2.5, 30, 33, P["chip"])
    d.text(83, 32.6, "Keycloak", size=11.5)
    rows = [
        (19, "주소창", "gray", "Valid redirect URIs", "코드를 붙여\n이 주소로 옮겨 가라", "left"),
        (5, "앱 화면의\n스크립트", "blue", "Web origins", "토큰을 달라\n(어느 사이트의 화면인지 함께)", "right"),
    ]
    for y, who, color, field, label, way in rows:
        d.box(4.5, y, 25, 10, P[color])
        d.text(17, y + 5, who, size=11)
        d.box(70.5, y, 25, 10, P["purple"])
        d.text(83, y + 5, field, size=11)
        if way == "left":
            d.arrow(70.2, y + 3.4, 29.8, y + 3.4)
        else:
            d.arrow(29.8, y + 3.4, 70.2, y + 3.4)
        d.text(50, y + 7, label, size=10.2)


diagram("05-uri-and-origin", draw, w=9.6, h=3.7, ymax=38)
