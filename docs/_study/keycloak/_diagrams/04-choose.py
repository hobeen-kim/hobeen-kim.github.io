"""CH04 6절 Realm을 나눌지 고르는 순서 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("데이터를 다른 나라나\n다른 DB에 두어야 하나?", "Keycloak과 DB를\n따로 세운다", "brown"),
    ("로그인 규칙과 관리자를\n완전히 나눠야 하나?", "Realm을 나눈다", "purple"),
    ("고객사마다 구성원을\n묶어야 하나?", "Realm 하나에\nOrganizations를 쓴다", "purple"),
]


def draw(d):
    P = d.P
    qx, qw, ax, aw, h, pitch, top = 6, 40, 62, 32, 8.4, 13.4, 51
    for i, (q, a, color) in enumerate(ROWS):
        y = top - pitch * i - h
        d.box(qx, y, qw, h, P["gray"])
        d.text(qx + qw / 2, y + h / 2, q, size=11)
        d.box(ax, y, aw, h, P[color])
        d.text(ax + aw / 2, y + h / 2, a, size=11)
        d.arrow(qx + qw + 0.6, y + h / 2, ax - 0.6, y + h / 2)
        d.text((qx + qw + ax) / 2, y + h / 2 + 1.7, "예", size=10, color=P["dim"])
        d.arrow(qx + qw / 2, y - 0.4, qx + qw / 2, y - pitch + h + 0.4)
        d.text(qx + qw / 2 + 5, y - (pitch - h) / 2, "아니오", size=10, color=P["dim"])
    y = top - pitch * len(ROWS) - h
    d.box(qx, y, qw, h, P["blue"])
    d.text(qx + qw / 2, y + h / 2, "Realm 하나에\n클라이언트를 더한다", size=11)


diagram("04-choose", draw, w=8.6, h=5.0, ymax=53)
