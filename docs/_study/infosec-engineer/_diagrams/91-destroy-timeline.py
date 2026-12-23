"""CH91 5절 민지가 탈퇴한 뒤 자료마다 파기되는 때 (light/dark PNG). 간격은 실제 시간에 비례하지 않는다."""
from _common import diagram

SIZE = 11.5
YMAX = 36
AT = [("기록이 생긴 날", 25), ("탈퇴", 43), ("탈퇴 5일 뒤", 53), ("생긴 지 3년", 73), ("생긴 지 5년", 91)]
ROWS = [
    ("회원 정보,", "홍보에 쓰던 번호", 19.6, 53, False),
    ("상담과 분쟁 기록", "", 11.2, 73, True),
    ("주문과 결제 기록", "", 2.8, 91, True),
]


def draw(d):
    P = d.P
    for name, x in AT:
        d.text(x, 33.4, name, size=SIZE, color=P["accent"], weight="bold")
        d.ax.plot([x, x], [1.6, 31.2], color=P["edge"], lw=1, ls=(0, (4, 4)), zorder=1)
    for a, b, y, end, keep in ROWS:
        if b:
            d.text(1, y + 4.2, a, size=SIZE, ha="left")
            d.text(1, y + 1.2, b, size=SIZE, ha="left")
        else:
            d.text(1, y + 2.7, a, size=SIZE, ha="left")
        stop = 43 if keep else end
        d.box(25, y, stop - 25, 5.4, P["blue"], r=0.02)
        d.text((25 + 43) / 2, y + 2.7, "쓰던 동안", size=SIZE)
        if keep:
            d.box(43, y, end - 43, 5.4, P["green"], ec=P["accent"], lw=1.8, r=0.02)
            d.text((43 + end) / 2, y + 2.7, "떼어 보관", size=SIZE)
        d.text(end + 1.2, y + 2.7, "파기", size=SIZE, color=P["orange"], weight="bold", ha="left")


diagram("91-destroy-timeline", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
