"""CH19 2절 소라가 하루 동안 받은 티켓 셋의 유효 기간과 인증자를 만든 때 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

LEFT, RIGHT, H0, H1 = 21.0, 98.5, 8, 20


def at(h, m=0):
    return LEFT + (RIGHT - LEFT) * (h + m / 60 - H0) / (H1 - H0)


END = at(18, 52)
BARS = [
    ("TGT", at(8, 52), "purple", "08:52에 AS가 발급"),
    ("파일 서버 티켓", at(9, 10), "green", "09:10에 TGS가 발급"),
    ("주문 관리 화면 티켓", at(14, 3), "blue", "14:03에 TGS가 발급"),
]
USES = [(9, 10), (11, 5), (14, 3), (16, 40)]


def draw(d):
    P = d.P
    top, step, h, low = 26.0, 7.0, 5.0, 1.0
    for hour in range(H0, H1 + 1, 2):
        x = at(hour)
        d.ax.plot([x, x], [low, 32.4], color=P["edge"], lw=0.8, ls=":", zorder=1)
        d.text(x, 34.0, f"{hour}시", size=10.5, color=P["dim"])
    for i, (name, x, color, label) in enumerate(BARS):
        y = top - i * step
        d.text(LEFT - 1.5, y + h / 2, name, size=11, ha="right")
        d.box(x, y, END - x, h, P[color])
        d.text(x + 1.2, y + h / 2, label, size=10.5, ha="left")
    y = top - 3 * step - 2.6
    d.text(LEFT - 1.5, y + h / 2, "인증자\n(앞뒤 5분)", size=11, ha="right")
    for hh, mm in USES:
        x, w = at(hh, mm), at(8, 10) - at(8)
        d.ax.add_patch(Rectangle((x - w / 2, y), w, h, facecolor=P["accent"], edgecolor="none", zorder=4))
        d.text(x + 1.3, y + h / 2, f"{hh:02d}:{mm:02d}", size=10, color=P["dim"], ha="left")
    d.ax.plot([END, END], [low, 32.4], color=P["accent"], lw=2.0, zorder=5)
    d.text(END + 0.8, 30.4, "18:52", size=11, color=P["accent"], ha="left", weight="bold")


diagram("19-ticket-lifetime", draw, w=11, h=4.0, ymax=36)
