"""CH18 3절 바깥에서 처음 온 사람을 Keycloak이 처리하는 순서 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def ask(y, s):
        d.box(2, y, 31, 8, P["bg"], ec=P["accent"], lw=1.8)
        d.text(17.5, y + 4, s, size=11.4)

    def do(x, y, w, s, color="purple"):
        d.box(x, y, w, 8, P[color])
        d.text(x + w / 2, y + 4, s, size=11.2)

    ask(41, "이미 이어 둔 계정이\n있는가?")
    ask(27, "이름, 성, 이메일이\n다 왔는가?")
    ask(13, "같은 이메일이나 아이디가\n이미 있는가?")
    do(2, 0.6, 31, "새 계정을 만들어 잇는다")
    do(46, 41, 23, "그 계정으로 로그인")
    do(46, 27, 23, "빠진 값을\n묻는 화면")
    do(46, 13, 23, "본인인지 확인한다\n(메일이나 비밀번호)")
    do(76.5, 13, 21.5, "그 계정에 잇는다")

    for y, s in ((45, "있다"), (31, "아니다"), (17, "있다")):
        d.arrow(33.4, y, 45.6, y)
        d.text(39.4, y + 1.8, s, size=10.4)
    d.arrow(69.4, 17, 76.1, 17)
    for y1, y2, s in ((40.7, 35.4, "없다"), (26.7, 21.4, "그렇다"), (12.7, 9.0, "없다")):
        d.arrow(17.5, y1, 17.5, y2)
        d.text(13.4, (y1 + y2) / 2, s, size=10.4)
    d.ax.plot([57.5, 57.5, 20.5], [26.7, 24.0, 24.0], color=P["edge"], lw=1.4, zorder=3)
    d.arrow(22, 24.0, 18.0, 24.0, color=P["edge"], lw=1.4)


diagram("18-first-login", draw, w=10, h=5.0, ymax=50)
