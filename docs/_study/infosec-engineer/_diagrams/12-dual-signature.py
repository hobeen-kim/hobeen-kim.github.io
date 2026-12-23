"""CH12 4절 이중서명: 두 자료의 해시값을 묶어 서명하고, 받는 쪽마다 자기 몫만 준다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 12, 44
ROW1, ROW2 = 38, 27.5
MIDDLE = (ROW1 + ROW2) / 2


def draw(d):
    P = d.P

    def node(x, y, s, color, w=12.5, h=6, size=11, ec=None, lw=1.4):
        d.box(x - w / 2, y - h / 2, w, h, P[color], ec=ec, lw=lw)
        d.text(x, y, s, size=size)

    node(8, ROW1, "주문 정보", "green")
    node(8, ROW2, "지불 정보", "green")
    node(24.5, ROW1, "해시 함수", "purple")
    node(24.5, ROW2, "해시 함수", "purple")
    node(42, MIDDLE, "두 해시값을\n이어 붙인다", "gray", w=14, h=7)
    node(59.5, MIDDLE, "해시 함수", "purple")
    node(76, MIDDLE, "서명 계산", "purple")
    node(92, MIDDLE, "이중서명", "blue", ec=P["accent"], lw=2.4)
    node(76, 41, "민지의 개인키", "gray", w=15.5, h=4.6)

    for y in (ROW1, ROW2):
        d.arrow(14.5, y, 18, y, color=P["edge"])
        bend = MIDDLE + (1.6 if y == ROW1 else -1.6)
        d.path([(31, y), (33, y), (33, bend), (35, bend)], color=P["edge"])
    for x1, x2 in ((49.2, 53.1), (66, 69.6), (82.4, 85.6)):
        d.arrow(x1, MIDDLE, x2, MIDDLE, color=P["edge"])
    d.arrow(76, 38.5, 76, MIDDLE + 3.2, color=P["edge"])

    for left, who, mine, other in ((1, "상점이 받는 것", "주문 정보", "지불 정보의\n해시값"),
                                   (51, "은행이 받는 것", "지불 정보", "주문 정보의\n해시값")):
        d.box(left, 1.5, 48, 17.5, P["chip"])
        d.text(left + 24, 15.8, who, size=12, weight="bold")
        node(left + 8.8, 7.6, mine, "green", w=13.5, h=7.2)
        node(left + 24, 7.6, other, "gray", w=13.5, h=7.2)
        node(left + 39.2, 7.6, "이중서명", "blue", w=13.5, h=7.2)


diagram("12-dual-signature", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
