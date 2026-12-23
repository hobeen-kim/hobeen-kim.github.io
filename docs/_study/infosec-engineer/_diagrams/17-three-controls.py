"""CH17 4절 회원 명단에 닿는 두 길과 접근통제의 세 갈래 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 44
PATHS = [
    (23.6, "네트워크로 오는 길", ["방화벽", "로그인", "권한 검사"], "기술적"),
    (6.0, "걸어서 오는 길", ["사무실 출입문", "서버실 잠금장치", "서버 캐비닛"], "물리적"),
]
BOX_W, BOX_H = 15.0, 6.4
X0, STEP = 23.0, 18.6


def draw(d):
    P = d.P
    d.box(1.0, 1.0, 98.0, 42.0, P["bg"], ec=P["accent"], lw=2.0)
    d.text(3.2, 39.6, "관리적", size=SIZE + 1, color=P["accent"], weight="bold", ha="left")
    d.text(13.0, 39.6, "누구에게 계정과 카드를 주고, 언제 거두고, 누가 살펴볼지 정한 규칙", size=SIZE - 0.5, ha="left")

    d.box(81.0, 6.0, 15.6, 24.0, P["green"])
    d.text(88.8, 20.0, "회원 명단", size=SIZE, weight="bold")
    d.text(88.8, 16.2, "db", size=SIZE)

    for y, start, gates, kind in PATHS:
        mid = y + BOX_H / 2
        d.box(3.4, y, 15.6, BOX_H, P["gray"])
        d.text(11.2, mid, start, size=SIZE - 1)
        prev = 19.0
        for i, gate in enumerate(gates):
            x = X0 + i * STEP
            d.arrow(prev, mid, x, mid)
            d.box(x, y, BOX_W, BOX_H, P["bg"], ec=P["accent"], lw=2.0)
            d.text(x + BOX_W / 2, mid, gate, size=SIZE - 1)
            prev = x + BOX_W
        d.arrow(prev, mid, 81.0, mid)
        d.text(X0, y + BOX_H + 2.4, kind, size=SIZE + 1, color=P["accent"], weight="bold", ha="left")


diagram("17-three-controls", draw, w=9.8, h=YMAX * 0.1, ymax=YMAX)
