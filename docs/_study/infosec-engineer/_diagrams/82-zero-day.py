"""CH82 1절 취약점의 일생과 제로데이 (light/dark PNG)."""
from _common import diagram

POINTS = [(9, "결함이\n생긴다"), (33, "공격자가\n먼저 찾는다"), (62, "공개되고\n패치가 나온다"), (91, "우리 서버에\n적용한다")]


def draw(d):
    P = d.P
    y = 14
    d.box(33, y - 3, 29, 6, P["brown"])
    d.text(47.5, y, "제로데이", size=13, weight="bold")
    d.box(62, y - 3, 29, 6, P["gray"])
    d.text(76.5, y, "우리가 늦은 동안", size=13, weight="bold")
    d.ax.plot([3, 97], [y - 3, y - 3], color=P["dim"], lw=1.6, zorder=1)
    for x, label in POINTS:
        d.ax.plot([x, x], [y - 4.4, y + 5.2], color=P["accent"] if x == 91 else P["edge"], lw=2.2, zorder=3)
        d.text(x, y + 8.4, label, size=12)
    d.text(47.5, y - 6.6, "막을 패치가 없다", size=11.5, color=P["dim"])
    d.text(76.5, y - 6.6, "패치는 있는데 안 넣었다", size=11.5, color=P["dim"])


diagram("82-zero-day", draw, w=11.5, h=3.1, ymax=27)
