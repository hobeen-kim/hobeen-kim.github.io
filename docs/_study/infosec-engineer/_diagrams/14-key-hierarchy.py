"""CH14 1절 봉투 암호화: HSM의 KEK 하나가 자료마다 다른 DEK를 감싼다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11, 43
ROWS = [(30.5, "회원 명단"), (18.5, "주문 기록"), (6.5, "작업 기록")]
KX, DX, RX = 14, 50, 82
BH = 7


def draw(d):
    P = d.P

    def node(x, y, w, s, color, hot=False):
        d.box(x - w / 2, y - BH / 2, w, BH, P[color], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.4)
        d.text(x, y, s, size=11.5)

    d.box(2, 10, 24, 17, P["purple"])
    d.text(14, 24.3, "HSM", size=12)
    node(KX, 16.7, 17, "KEK", "gray", hot=True)
    d.box(36, 0.8, 62, 38, P["chip"])
    d.text(67, 36.6, "db 서버", size=12)
    d.text(33.3, 32.8, "감싼다", size=10.5)
    d.text(65.2, 32.8, "잠근다", size=10.5)
    for y, name in ROWS:
        node(DX, y, 21, "DEK\n(감싸서 보관)", "blue")
        node(RX, y, 24, f"암호화한\n{name}", "blue")
        d.arrow(DX + 10.5, y, RX - 12, y, color=P["edge"])
        d.path([(26, 18.5), (31, 18.5), (31, y), (DX - 10.5, y)] if y != 18.5 else [(26, y), (DX - 10.5, y)])


diagram("14-key-hierarchy", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
