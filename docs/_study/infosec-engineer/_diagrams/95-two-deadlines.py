"""CH95 4절 사고를 안 때부터 도는 두 법의 시계 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 36
START, END = 33.0, 94.0


def at(hours):
    return START + (END - START) * hours / 72


def draw(d):
    P, ax = d.P, d.ax
    for hours, day, what in ((0, "월요일 아침", "사고를 알았다"), (24, "화요일 아침", None), (72, "목요일 아침", None)):
        x = at(hours)
        d.text(x, 33.8, day, size=SIZE + 0.5, weight="bold", color=P["accent"])
        if what:
            d.text(x, 30.6, what, size=SIZE - 0.5)
        ax.plot([x, x], [1.4, 28.6 if what else 31.6], color=P["accent"] if hours == 0 else P["edge"],
                lw=1.8 if hours == 0 else 1.0, ls="-" if hours == 0 else (0, (4, 4)), zorder=1)

    for y, law, duty in ((21.4, "정보통신망법", "침해사고 신고"), (12.2, "정보통신망법", "이용자에게 통지"),
                         (3.0, "개인정보 보호법", "유출 통지와 신고")):
        d.text(1, y + 4.2, duty, size=SIZE + 0.5, weight="bold", ha="left")
        d.text(1, y + 1.0, law, size=SIZE - 0.5, color=P["dim"], ha="left")

    d.box(at(0), 21.2, at(24) - at(0), 5.8, P["blue"], ec=P["accent"], lw=2.2, r=0.02)
    d.text(at(12), 24.1, "24시간", size=SIZE + 0.5, weight="bold")
    d.arrow(at(0), 14.9, at(7), 14.9, lw=2.4)
    d.text(at(8), 14.9, "지체 없이", size=SIZE + 0.5, weight="bold", ha="left")
    d.box(at(0), 2.8, at(72) - at(0), 5.8, P["purple"], r=0.02)
    d.text(at(36), 5.7, "72시간", size=SIZE + 0.5, weight="bold")


diagram("95-two-deadlines", draw, w=9.6, h=YMAX * 0.1, ymax=YMAX)
