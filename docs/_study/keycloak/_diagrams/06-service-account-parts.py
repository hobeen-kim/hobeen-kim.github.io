"""CH06 2절 클라이언트에 딸린 서비스 계정 사용자와, 토큰의 값이 온 곳 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 25, 17, 11, P["blue"])
    d.text(10, 30.5, "밭 통계 배치\n(프로그램)", size=10.6)
    d.box(27.5, 1.5, 71, 41, P["bg"], ec=P["accent"], lw=1.8)
    d.text(30, 39.8, "Keycloak의 saessak Realm", size=10, ha="left", color=P["dim"])
    cols = [
        (30.5, 17, "클라이언트\nfield-batch", "blue", "client_id"),
        (54, 22, "사용자\nservice-account-\nfield-batch", "gray", "sub"),
        (82.5, 13.5, "역할\nview-users", "chip", "역할"),
    ]
    d.box(30.5, 4.5, 65.5, 8, P["green"])
    d.text(63.2, 2.9, "발급된 토큰", size=9.4, color=P["dim"])
    for x, w, name, color, claim in cols:
        d.box(x, 25, w, 11, P[color])
        d.text(x + w / 2, 30.5, name, size=10.2)
        d.arrow(x + w / 2, 24.6, x + w / 2, 13, color=P["edge"], lw=1.4)
        d.text(x + w / 2, 8.5, claim, size=10.6)
    d.arrow(18.9, 30.5, 30, 30.5)
    d.text(23, 33, "시크릿", size=9.4, color=P["dim"])
    d.arrow(47.9, 30.5, 53.5, 30.5)
    d.text(50.7, 33, "딸린다", size=9.4, color=P["dim"])
    d.arrow(82.1, 30.5, 76.5, 30.5)
    d.text(79.3, 33, "붙인다", size=9.4, color=P["dim"])


diagram("06-service-account-parts", draw, w=10.5, h=4.4, ymax=44)
