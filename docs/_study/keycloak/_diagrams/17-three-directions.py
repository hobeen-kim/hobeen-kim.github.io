"""17장 1절: 회사 계정을 쓰는 세 방향. LDAP은 읽으러 가고, SCIM은 넣어 주고, 계정 중개는 로그인을 맡긴다."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(72, 4, 24, 40, P["purple"])
    d.text(84, 24, "새싹농장의\nKeycloak", size=12.5)
    rows = [
        (36, "회사 LDAP", "사용자 연동"),
        (24, "인사 시스템", "SCIM"),
        (9.5, "초록영농조합의\n로그인 서버", "계정 중개(18장)"),
    ]
    for y, who, name in rows:
        d.box(4, y - 4.6, 24, 9.2, P["brown"])
        d.text(16, y, who, size=11.5)
        d.text(50, y - 2.8 if y > 20 else 1.9, name, size=10, color=P["dim"])
    d.arrow(71.4, 36, 28.6, 36)
    d.text(50, 38.8, "로그인할 때마다 사람을 찾고 비밀번호를 물어본다", size=10.2)
    d.arrow(28.6, 24, 71.4, 24)
    d.text(50, 26.8, "사람이 바뀔 때마다 만들고 끄라고 알려 준다", size=10.2)
    d.arrow(71.4, 11, 28.6, 11)
    d.text(50, 13.8, "로그인하라고 사람을 보낸다", size=10.2)
    d.arrow(28.6, 8, 71.4, 8, ls="--")
    d.text(50, 5.4, "누구인지 확인한 결과를 돌려준다", size=10.2)


diagram("17-three-directions", draw, w=10.5, h=4.9, ymax=47)
