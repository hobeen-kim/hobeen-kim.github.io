"""CH21 3절 네이버의 응답에서 값이 있는 곳과 OIDC가 찾는 곳 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 네이버의 응답
    d.text(20, 40.2, "네이버의 사용자 정보 응답", size=11.5)
    d.box(3, 2, 34, 35, P["chip"])
    d.text(6, 33.6, "resultcode", size=10.3, ha="left", color=P["dim"])
    d.text(6, 29.8, "message", size=10.3, ha="left", color=P["dim"])
    d.box(6, 4, 28, 22.6, P["purple"])
    d.text(20, 23.6, "response", size=10.8)
    for y, k, v in ((16.4, "id", "32742776"), (10.8, "name", "김민지"), (5.2, "email", "minji@…")):
        d.box(8, y, 24, 4.6, P["bg"])
        d.text(10, y + 2.3, k, size=10, ha="left")
        d.text(17.6, y + 2.3, v, size=10, ha="left", color=P["dim"])

    # OIDC가 찾는 곳
    d.text(81, 40.2, "OIDC가 맨 바깥에서 찾는 값", size=11.5)
    d.box(64, 2, 34, 35, P["chip"])
    for y, k in ((16.4, "sub"), (10.8, "name"), (5.2, "email")):
        d.box(69, y, 24, 4.6, P["bg"])
        d.text(81, y + 2.3, k, size=10)
        d.arrow(32.8, y + 2.3, 68.2, y + 2.3)
    d.text(50.5, 21.2, "이름도 바꿔 적는다", size=10, color=P["accent"])
    d.arrow(63.2, 31.8, 38, 31.8, color=P["orange"], ls="--")
    d.text(50.5, 34.4, "여기에는 sub가 없다", size=10, color=P["orange"])
    d.text(81, 31.8, "맨 바깥만 들여다본다", size=10, color=P["dim"])


diagram("21-naver-shape", draw, w=10.5, h=4.6, ymax=43)
