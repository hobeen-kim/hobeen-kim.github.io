"""CH07 2절 비밀번호를 정할 때 저장하는 것과 로그인할 때 견주는 것 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    rows = [
        (25, "비밀번호를\n정할 때", "새 비밀번호", "무작위로 만든 소금", "해시"),
        (5, "로그인할 때", "입력한 비밀번호", "DB에서 꺼낸 소금", "해시"),
    ]
    for y, when, pw, salt, out in rows:
        d.text(1.5, y + 6.5, when, size=10.8, ha="left")
        d.box(16, y + 7.4, 19, 5.6, P["gray"])
        d.text(25.5, y + 10.2, pw, size=10)
        d.box(16, y, 19, 5.6, P["chip"])
        d.text(25.5, y + 2.8, salt, size=10)
        d.box(43, y + 1.2, 17, 10.6, P["purple"])
        d.text(51.5, y + 6.5, "일부러 느린 계산\n(Argon2)", size=10.2)
        d.arrow(35.5, y + 10.2, 42.4, y + 8)
        d.arrow(35.5, y + 2.8, 42.4, y + 5)
        d.box(67.5, y + 3.4, 9, 6.2, P["green"])
        d.text(72, y + 6.5, out, size=10.4)
        d.arrow(60.5, y + 6.5, 67, y + 6.5)
    d.box(84.5, 26.4, 14, 10.2, P["chip"])
    d.text(91.5, 31.5, "DB\n(소금, 해시)", size=10)
    d.arrow(77, 31.5, 84, 31.5)
    d.box(84.5, 6.4, 14, 10.2, P["purple"])
    d.text(91.5, 11.5, "둘이\n같은가", size=10)
    d.arrow(77, 11.5, 84, 11.5)
    d.arrow(91.5, 26, 91.5, 17.2, color=P["edge"], lw=1.4)


diagram("07-password-hash", draw, w=10.5, h=4.0, ymax=40)
