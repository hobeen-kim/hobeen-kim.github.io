"""CH14 3절 비밀번호 기반 암호화(PBE): 비밀번호와 솔트로 키를 만들어 파일을 잠근다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11.6, 45
C = [10, 36, 62, 89]
ROW = 26
BW, BH = 16, 6.8


def draw(d):
    P = d.P
    h, v = BW / 2, BH / 2

    def node(x, y, s, color, hot=False, w=BW):
        d.box(x - w / 2, y - v, w, BH, P[color], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.4)
        d.text(x, y, s, size=11.5)

    node(C[0], ROW, "비밀번호", "gray", hot=True)
    node(C[1], ROW, "PBKDF2\n(60만 번 반복)", "purple", w=18)
    node(C[2], ROW, "키", "gray", hot=True, w=11)
    node(C[3], ROW, "AES 암호화", "purple", w=18)
    node(C[3], 40, "회원 명단 파일", "green", w=18)
    d.box(25.5, 1.4, 74, 12.6, P["chip"])
    d.text(62, 7.7, "저장하는 것", size=12)
    node(C[1], 7.7, "솔트", "gray", w=18)
    node(C[3], 7.7, "암호문", "blue", w=18)

    d.arrow(C[0] + h, ROW, C[1] - 9, ROW)
    d.arrow(C[1] + 9, ROW, C[2] - 5.5, ROW)
    d.arrow(C[2] + 5.5, ROW, C[3] - 9, ROW)
    d.arrow(C[1], 7.7 + v, C[1], ROW - v, color=P["edge"])
    d.arrow(C[3], 40 - v, C[3], ROW + v, color=P["edge"])
    d.arrow(C[3], ROW - v, C[3], 7.7 + v, color=P["edge"])


diagram("14-pbe", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
