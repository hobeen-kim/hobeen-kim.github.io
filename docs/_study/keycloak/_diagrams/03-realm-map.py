"""CH03 2절 서버 하나 안의 Realm들과 Realm에 들어 있는 것 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 1.5, 97, 43, P["chip"])
    d.text(4, 41.6, "Keycloak 서버 하나", size=11, ha="left")
    d.box(4, 5, 20, 33, P["gray"])
    d.text(14, 34.4, "master", size=12)
    d.box(5.8, 8, 16.4, 21.4, P["blue"])
    d.text(14, 18.7, "Keycloak을\n관리하는\n사람", size=10.4)
    d.box(33, 5, 63, 33, P["bg"], ec=P["accent"], lw=1.8)
    d.text(64.5, 34.4, "saessak", size=12)
    cells = [
        ("사용자, 그룹, 역할", "blue"), ("클라이언트", "blue"), ("클라이언트 스코프", "green"),
        ("인증 흐름", "purple"), ("세션", "brown"), ("서명 키", "green"),
    ]
    for i, (name, color) in enumerate(cells):
        x, y = 36 + (i % 3) * 19.6, 20 - (i // 3) * 12
        d.box(x, y, 17.8, 9.4, P[color])
        d.text(x + 8.9, y + 4.7, name, size=10.4)
    d.arrow(24.6, 21.5, 32.4, 21.5, color=P["edge"], lw=1.6)
    d.text(28.5, 24, "관리", size=9.6, color=P["dim"])


diagram("03-realm-map", draw, w=10, h=4.6, ymax=46)
