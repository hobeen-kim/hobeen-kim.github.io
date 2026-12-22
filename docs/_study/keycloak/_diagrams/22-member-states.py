"""CH22 4절 옛 회원이 거치는 세 상태와, 상태마다 누가 주인인지 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    states = [
        (1.5, "아직 안 온 사람", "Keycloak에 없다", "회원 DB가 주인", "brown"),
        (37.5, "가져오기만 한 사람", "연결이 있고\n비밀번호는 없다", "회원 DB가 주인", "brown"),
        (73.5, "옮긴 사람", "연결이 없고\nArgon2 해시가 있다", "Keycloak이 주인", "purple"),
    ]
    for x, name, inside, owner, color in states:
        d.box(x, 5, 25, 19, P[color])
        d.text(x + 12.5, 20.6, name, size=11.2, weight="bold")
        d.text(x + 12.5, 14.6, inside, size=10)
        d.text(x + 12.5, 7.8, owner, size=9.8)
    d.arrow(27.2, 14.5, 36.8, 14.5)
    d.text(32, 18.4, "비밀번호가\n틀렸다", size=9.6)
    d.arrow(63.2, 14.5, 72.8, 14.5)
    d.text(68, 18.4, "비밀번호가\n맞았다", size=9.6)
    d.arrow(14, 24.6, 86, 24.6, rad=-0.13, lw=2.2)
    d.text(50, 31.6, "처음부터 비밀번호가 맞았다", size=10)


diagram("22-member-states", draw, w=10.5, h=3.6, ymax=35)
