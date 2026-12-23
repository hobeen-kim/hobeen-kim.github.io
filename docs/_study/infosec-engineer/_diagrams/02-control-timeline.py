"""CH02 3절 사고의 앞과 뒤에 놓은 여섯 가지 통제 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 38
W, H = 17, 13.4
Y = 15.4
BOXES = [
    (1.0, "억제", "기록하고 처벌한다는\n경고문"),
    (20.0, "예방", "로그인할 때\n휴대폰 확인"),
    (44.0, "탐지", "쉬는 날 명단을\n내려받으면 알림"),
    (63.0, "교정", "공용 계정을\n없앤다"),
    (82.0, "복구", "백업으로 주문을\n되돌린다"),
]
EVENT = 40.5


def draw(d):
    P, ax = d.P, d.ax
    d.arrow(1, 32.4, 99.4, 32.4, color=P["dim"], lw=1.6)
    d.text(19, 35.0, "사고가 나기 전", size=SIZE, color=P["dim"])
    d.text(71.5, 35.0, "사고가 난 뒤", size=SIZE, color=P["dim"])
    ax.plot([EVENT, EVENT], [15.0, 32.4], color=P["orange"], lw=1.6, ls=(0, (4, 3)), zorder=2)
    ax.plot([EVENT], [32.4], marker="o", ms=11, mfc=P["orange"], mec=P["orange"], zorder=6)
    d.text(EVENT, 35.4, "사고", size=SIZE + 1, color=P["orange"], weight="bold")

    for x, name, what in BOXES:
        d.box(x, Y, W, H, P["bg"], ec=P["accent"], lw=1.6)
        d.text(x + W / 2, Y + 10.2, name, size=SIZE + 1, color=P["accent"], weight="bold")
        d.text(x + W / 2, Y + 4.6, what, size=SIZE - 0.5)

    d.box(1.0, 2.0, 98.0, 7.4, P["gray"])
    d.text(9.5, 5.7, "보완", size=SIZE + 1, color=P["accent"], weight="bold")
    d.text(18.5, 5.7, "위의 통제를 쓸 수 없을 때 그 자리를 대신한다", size=SIZE - 0.5, ha="left")
    for x, _, _ in BOXES:
        d.arrow(x + W / 2, 9.8, x + W / 2, 15.0, color=P["dim"], lw=1.2, ls="--")


diagram("02-control-timeline", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
