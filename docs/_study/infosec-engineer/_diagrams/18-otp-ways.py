"""CH18 3절 OTP의 세 방식에서 움직이는 값이 어디서 오는가 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 46
ROWS = [
    ("시간 동기", "시계 09:20", "시계 09:20", None),
    ("이벤트 동기", "누른 횟수 3", "받은 횟수 3", None),
    ("질의응답", "받은 난수 4817", "만든 난수 4817", "질의: 난수 4817"),
]
H, STEP = 11.0, 14.6
PHONE, SERVER, W = 17.0, 73.0, 26.0


def draw(d):
    P = d.P
    d.text(PHONE + W / 2, 43.6, "단말", size=SIZE + 0.5, weight="bold")
    d.text(SERVER + W / 2, 43.6, "서버", size=SIZE + 0.5, weight="bold")
    for i, (name, phone, server, ask) in enumerate(ROWS):
        y = 30.4 - i * STEP
        mid = y + H / 2
        d.text(1.0, mid, name, size=SIZE + 0.5, color=P["accent"], weight="bold", ha="left")
        for x, value, color in ((PHONE, phone, "gray"), (SERVER, server, "blue")):
            d.box(x, y, W, H, P[color])
            d.box(x + 1.4, y + 2.2, 8.4, 6.6, P["purple"])
            d.text(x + 5.6, mid, "비밀 키", size=SIZE - 1)
            d.text(x + 18.0, mid, value, size=SIZE - 0.5)
        if ask:
            d.arrow(SERVER - 0.4, mid + 2.6, PHONE + W + 0.4, mid + 2.6, ls="--")
            d.text((PHONE + W + SERVER) / 2, mid + 4.7, ask, size=SIZE - 0.5)
            d.arrow(PHONE + W + 0.4, mid - 2.6, SERVER - 0.4, mid - 2.6)
            d.text((PHONE + W + SERVER) / 2, mid - 0.6, "응답: 계산한 번호", size=SIZE - 0.5)
        else:
            d.arrow(PHONE + W + 0.4, mid, SERVER - 0.4, mid)
            d.text((PHONE + W + SERVER) / 2, mid + 2.1, "계산한 번호", size=SIZE - 0.5)


diagram("18-otp-ways", draw, w=9.8, h=YMAX * 0.1, ymax=YMAX)
