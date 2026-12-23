"""CH94 5절 유출 하나에 따라붙는 세 갈래의 책임 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 34
W = 30
COLS = [
    (1.5, "피해를 본 사람", "손해배상", "피해를 물어 준다"),
    (35.0, "개인정보 보호위원회", "과징금, 과태료", "나라에 돈을 낸다"),
    (68.5, "형사 재판을 하는 법원", "징역, 벌금", "어긴 사람이 벌을 받는다"),
]


def draw(d):
    P = d.P
    d.box(30, 26.6, 40, 6.2, P["brown"], ec=P["orange"])
    d.text(50, 29.7, "회원 명단이 샜다", size=SIZE + 0.5, weight="bold")
    d.ax.plot([50, 50], [23.6, 26.2], color=P["dim"], lw=1.6, zorder=1)
    d.ax.plot([COLS[0][0] + W / 2, COLS[2][0] + W / 2], [23.6, 23.6], color=P["dim"], lw=1.6, zorder=1)
    for x, who, name, what in COLS:
        cx = x + W / 2
        d.arrow(cx, 23.6, cx, 19.8, color=P["dim"], lw=1.6)
        d.box(x, 13.0, W, 6.2, P["purple"])
        d.text(cx, 16.1, who, size=SIZE)
        d.box(x, 1.0, W, 11.0, P["bg"], ec=P["accent"], lw=1.8)
        d.text(cx, 8.1, name, size=SIZE + 1.5, weight="bold", color=P["accent"])
        d.text(cx, 3.9, what, size=SIZE - 0.5)


diagram("94-three-liabilities", draw, w=9.6, h=YMAX * 0.1, ymax=YMAX)
