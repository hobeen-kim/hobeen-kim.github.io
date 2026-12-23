"""CH12 2절 전자서명 만들기와 확인하기: 해시값에 개인키로 서명하고 공개키로 확인한다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11, 42
LEFT, MID, RIGHT = 26.5, 50, 73.5
TOP, CENTER, BOTTOM = 31.5, 20, 8.5
BW, BH = 14.5, 6


def draw(d):
    P = d.P

    def node(x, y, s, color, w=BW, h=BH, ec=None, lw=1.4):
        d.box(x - w / 2, y - h / 2, w, h, P[color], ec=ec, lw=lw)
        d.text(x, y, s, size=11.5)

    d.box(1, 1.5, 36.5, 39, P["chip"])
    d.box(62.5, 1.5, 36.5, 39, P["chip"])
    d.text(19.2, 37.6, "민지", size=12.5, weight="bold")
    d.text(80.8, 37.6, "받는 사람", size=12.5, weight="bold")

    node(MID, TOP, "계약서", "green")
    node(MID, BOTTOM, "서명", "blue")
    for x in (LEFT, RIGHT):
        node(x, TOP, "해시 함수", "purple")
    node(LEFT, BOTTOM, "서명 계산", "purple")
    node(RIGHT, BOTTOM, "서명 확인", "purple")
    node(9.5, BOTTOM, "민지의\n개인키", "gray", w=11, h=6.6)
    node(90.5, BOTTOM, "민지의\n공개키", "gray", w=11, h=6.6)
    node(RIGHT, CENTER, "두 해시값이\n같은가", "gray", h=7, ec=P["accent"], lw=2.4)

    half, up = BW / 2 + 0.3, BH / 2 + 0.3
    d.arrow(MID - half, TOP, LEFT + half, TOP, color=P["edge"])
    d.arrow(MID + half, TOP, RIGHT - half, TOP)
    d.arrow(LEFT, TOP - up, LEFT, BOTTOM + up, color=P["edge"])
    d.text(LEFT - 1.2, CENTER, "해시값", size=10.5, color=P["dim"], ha="right")
    d.arrow(15.3, BOTTOM, LEFT - half, BOTTOM, color=P["edge"])
    d.arrow(LEFT + half, BOTTOM, MID - half, BOTTOM, color=P["edge"])
    d.arrow(MID + half, BOTTOM, RIGHT - half, BOTTOM)
    d.arrow(84.7, BOTTOM, RIGHT + half, BOTTOM, color=P["edge"])
    d.arrow(RIGHT, TOP - up, RIGHT, CENTER + 3.8, color=P["edge"])
    d.arrow(RIGHT, BOTTOM + up, RIGHT, CENTER - 3.8, color=P["edge"])
    d.text(RIGHT + 1.2, (TOP + CENTER) / 2, "해시값", size=10.5, color=P["dim"], ha="left")
    d.text(RIGHT + 1.2, (BOTTOM + CENTER) / 2, "해시값", size=10.5, color=P["dim"], ha="left")


diagram("12-sign-verify", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
