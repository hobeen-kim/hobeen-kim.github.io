"""CH35 1절 로그인과 얽힌 네 가지 일이 네 파일 가운데 어디에 적히는지 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 47
FILES = [("utmp", "who, w"), ("wtmp", "last"), ("btmp", "lastb"), ("lastlog", "lastlog")]
EVENTS = [
    ("들어왔다", ["한 줄 더한다", "한 줄 더한다", None, "새로 고친다"]),
    ("비밀번호를 틀렸다", [None, None, "한 줄 더한다", None]),
    ("나갔다", ["뺀다", "나간 때를 더한다", None, None]),
    ("서버가 다시 켜졌다", ["비운다", "켜진 때를 더한다", None, None]),
]
LEFT, COL, GAP = 23, 18.2, 0.9
TOP, ROW, H = 35.6, 9.0, 7.0


def draw(d):
    P = d.P
    for i, (name, command) in enumerate(FILES):
        x = LEFT + i * (COL + GAP)
        d.box(x, 38.0, COL, 8.0, P["blue"])
        d.text(x + COL / 2, 43.8, name, size=SIZE + 1, weight="bold")
        d.text(x + COL / 2, 40.4, command, size=SIZE - 0.5, color=P["dim"])
    for r, (event, cells) in enumerate(EVENTS):
        y = TOP - r * ROW - H
        d.box(1, y, 20.5, H, P["gray"])
        d.text(11.2, y + H / 2, event, size=SIZE)
        for i, cell in enumerate(cells):
            x = LEFT + i * (COL + GAP)
            if cell:
                d.box(x, y, COL, H, P["bg"], ec=P["accent"], lw=1.8)
                d.text(x + COL / 2, y + H / 2, cell, size=SIZE)
            else:
                d.box(x, y, COL, H, P["chip"], lw=0.8)


diagram("35-login-files", draw, w=10.4, h=4.7, ymax=YMAX)
