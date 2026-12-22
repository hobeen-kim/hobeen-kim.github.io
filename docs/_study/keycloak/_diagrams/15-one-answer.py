"""CH15 3절 세 가지 실패가 화면에는 같은 문구로, 이벤트에는 다른 이름으로 남는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    rows = [
        (31, "비밀번호가 틀렸다", "invalid_user_credentials"),
        (19, "잠긴 계정이다\n(비밀번호는 맞다)", "user_temporarily_disabled"),
        (7, "그런 아이디가 없다", "user_not_found"),
    ]
    d.text(14, 40.5, "사용자가 보는 화면", size=10, color=P["dim"])
    d.text(50, 40.5, "실제로 일어난 일", size=10, color=P["dim"])
    d.text(85, 40.5, "관리자가 보는 이벤트", size=10, color=P["dim"])
    d.box(1.5, 2.5, 25, 33, P["gray"])
    d.text(14, 19, "잘못된 사용자 이름\n또는 비밀번호입니다.", size=11)
    for y, what, event in rows:
        d.box(38, y - 4.2, 24, 8.4, P["purple"])
        d.text(50, y, what, size=10.4)
        d.box(72, y - 4.2, 26, 8.4, P["chip"])
        d.text(85, y, event, size=10.2)
        d.arrow(37.6, y, 27.2, y)
        d.arrow(62.4, y, 71.6, y)


diagram("15-one-answer", draw, w=10.5, h=4.4, ymax=43)
