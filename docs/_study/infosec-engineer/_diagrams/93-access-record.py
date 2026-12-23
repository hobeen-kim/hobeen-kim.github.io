"""CH93 4절 접속기록의 다섯 항목. 사고 때의 줄과 고친 뒤의 줄 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 27
X0, H = 10.4, 6.6
COLS = [("식별자", 15), ("접속일시", 19.4), ("접속지", 18), ("처리한 정보주체", 21), ("수행업무", 15)]
ROWS = [
    ("사고 때", "orange", ["admin", "12-19 19:32:51", "198.51.100.23", "4,210줄", "내려받기"], 9.4),
    ("고친 뒤", "accent", ["order1", "01-05 10:14:09", "192.168.30.24", "회원번호 3127", "조회"], 1.0),
]
NOTES = {0: "네 사람이 함께 쓴다", 3: "건수만 남았다"}


def draw(d):
    P = d.P
    for r, (label, hot, cells, y) in enumerate(ROWS):
        d.text(4.6, y + H / 2, label, size=SIZE + 0.5, weight="bold")
        x = X0
        for i, ((name, w), value) in enumerate(zip(COLS, cells)):
            cx = x + (w - 0.8) / 2
            if r == 0:
                d.text(cx, 24.4, name, size=SIZE, weight="bold")
                if i in NOTES:
                    d.text(cx, 18.9, NOTES[i], size=SIZE - 0.5, color=P[hot])
            d.box(x, y, w - 0.8, H, P["blue"], ec=P[hot] if i in NOTES else None,
                  lw=2.4 if i in NOTES else 1.2, r=0.015)
            d.text(cx, y + H / 2, value, size=SIZE)
            x += w


diagram("93-access-record", draw, w=9.8, h=YMAX * 0.1, ymax=YMAX)
