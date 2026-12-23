"""CH41 1절 40분 만에 끝난 1장의 공격과 열두 주에 걸친 APT를 같은 자에 놓은 시간선 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 34
LEFT, RIGHT, WEEKS = 15.0, 99.0, 12
STEP = (RIGHT - LEFT) / WEEKS
BAR_Y, BAR_H = 12.4, 8.4
# (이름, 덧붙일 말, 시작 주, 끝 주, 색)
PARTS = [
    ("준비", "새싹농장 밖에서", 0, 3, "chip"),
    ("침투", "3분", 3, 4, "brown"),
    ("탐색", "하루에 몇 분씩", 4, 9, "brown"),
    ("수집", "품종 기록", 9, 11, "brown"),
    ("유출", "3.2GB", 11, 12, "brown"),
]


def at(week):
    return LEFT + STEP * week


def draw(d):
    P, ax = d.P, d.ax
    for w in range(WEEKS):
        d.text(at(w + 0.5), 32.2, f"{w + 1}주", size=SIZE - 1, color=P["dim"])
        ax.plot([at(w), at(w)], [BAR_Y - 1.0, 30.4], color=P["edge"], lw=0.7, ls=(0, (2, 4)), zorder=1)
    ax.plot([at(WEEKS), at(WEEKS)], [BAR_Y - 1.0, 30.4], color=P["edge"], lw=0.7, ls=(0, (2, 4)), zorder=1)

    d.text(13.6, 25.8, "1장의 공격", size=SIZE, ha="right")
    ax.plot([at(0) + 0.35] * 2, [23.6, 28.0], color=P["orange"], lw=3.2, zorder=4)
    d.text(at(0) + 1.4, 25.8, "40분", size=SIZE, ha="left")

    d.text(13.6, BAR_Y + BAR_H / 2, "이번 공격", size=SIZE, ha="right")
    for name, note, a, b, color in PARTS:
        x, w = at(a) + 0.25, STEP * (b - a) - 0.5
        hot = color == "brown"
        d.box(x, BAR_Y, w, BAR_H, P[color], ec=P["orange"] if hot else None, lw=1.6 if hot else 1.2)
        d.text(x + w / 2, BAR_Y + 5.6, name, size=SIZE + 0.5, weight="bold")
        d.text(x + w / 2, BAR_Y + 2.5, note, size=SIZE - 1)

    y = 7.4
    ax.plot([at(3.5), at(11.5)], [y, y], color=P["accent"], lw=2.2, zorder=4)
    for x in (at(3.5), at(11.5)):
        ax.plot([x, x], [y, BAR_Y - 0.6], color=P["accent"], lw=2.2, zorder=4)
    d.text(at(7.5), 3.6, "막는 쪽이 알아챌 수 있었던 여덟 주", size=SIZE + 0.5, color=P["accent"], weight="bold")


diagram("41-apt-timeline", draw, w=11, h=YMAX * 0.108, ymax=YMAX)
