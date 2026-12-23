"""CH9 5절 하이브리드 암호: 글은 세션 키로, 세션 키는 받는 사람의 공개키로 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11.6, 43
C = [8.8, 29, 50, 71, 91.2]
TOP, MID, LOW = 31, 20, 9
BW, BH = 15, 6.6


def draw(d):
    P = d.P

    def node(x, y, s, color, hot=False):
        d.box(x - BW / 2, y - BH / 2, BW, BH, P[color], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.4)
        d.text(x, y, s, size=11.2)

    d.box(40, 2.2, 20, 35.6, P["chip"])
    d.text(50, 40.6, "보내는 것", size=12)
    d.text(18.9, 40.6, "민지", size=12.5)
    d.text(81.1, 40.6, "준호", size=12.5)

    node(C[0], TOP, "사진", "green")
    node(C[1], TOP, "대칭키로\n암호화", "purple")
    node(C[2], TOP, "암호문", "blue")
    node(C[3], TOP, "대칭키로\n복호화", "purple")
    node(C[4], TOP, "사진", "green")
    node(C[1], MID, "세션 키", "gray")
    node(C[3], MID, "세션 키", "gray")
    node(C[0], LOW, "준호의\n공개키", "gray")
    node(C[1], LOW, "공개키로\n암호화", "purple")
    node(C[2], LOW, "감싼\n세션 키", "blue")
    node(C[3], LOW, "개인키로\n복호화", "purple")
    node(C[4], LOW, "준호의\n개인키", "gray", hot=True)

    h, v = BW / 2, BH / 2
    for y in (TOP, LOW):
        d.arrow(C[1] + h, y, C[2] - h, y, color=P["edge"])
        d.arrow(C[2] + h, y, C[3] - h, y, color=P["edge"])
    d.arrow(C[0] + h, TOP, C[1] - h, TOP, color=P["edge"])
    d.arrow(C[3] + h, TOP, C[4] - h, TOP, color=P["edge"])
    d.arrow(C[0] + h, LOW, C[1] - h, LOW, color=P["edge"])
    d.arrow(C[4] - h, LOW, C[3] + h, LOW)
    d.arrow(C[1], MID + v, C[1], TOP - v)            # 세션 키가 사진을 잠근다
    d.arrow(C[1], MID - v, C[1], LOW + v)            # 세션 키가 공개키로 잠긴다
    d.arrow(C[3], LOW + v, C[3], MID - v)
    d.arrow(C[3], MID + v, C[3], TOP - v)


diagram("09-hybrid", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
