"""CH94 1절 72시간을 어디서부터 세는가. 토요일에 샜고 월요일에 알았다. 간격은 실제 시간에 비례한다 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 31
LEFT, RIGHT, HOURS = 9.0, 90.0, 109.47
# (샌 때부터 지난 시간, 날과 시각, 일)
POINTS = [
    (0.0, "토 19:32", "명단이 샜다"),
    (37.47, "월 09:00", "소라가 알았다"),
    (72.0, "화 19:32", ""),
    (109.47, "목 09:00", "통지와 신고의 기한"),
]


def at(h):
    return LEFT + (RIGHT - LEFT) * h / HOURS


def draw(d):
    P, ax = d.P, d.ax
    x = [at(h) for h, _, _ in POINTS]
    for i, (_, clock, what) in enumerate(POINTS):
        hot = i in (1, 3)
        d.text(x[i], 28.6, clock, size=SIZE + 0.5, weight="bold", color=P["accent"] if hot else P["dim"])
        d.text(x[i], 25.0, what, size=SIZE)
        ax.plot([x[i]] * 2, [2.0, 22.4], color=P["accent"] if i == 1 else P["edge"], lw=1.8 if i == 1 else 1.0,
                ls="-" if i == 1 else (0, (4, 4)), zorder=1)

    d.box(x[0], 13.4, x[2] - x[0], 6.0, P["bg"], ec=P["edge"], r=0.02)
    d.text(x[0] + 2, 16.4, "샌 때부터 센 72시간", size=SIZE, color=P["dim"], ha="left")
    d.text((x[1] + x[2]) / 2, 16.4, "틀린 셈", size=SIZE, color=P["orange"], weight="bold")
    d.box(x[1], 3.4, x[3] - x[1], 6.0, P["purple"], ec=P["accent"], lw=2.2, r=0.02)
    d.text((x[1] + x[3]) / 2, 6.4, "안 때부터 센 72시간", size=SIZE + 0.5, weight="bold")


diagram("94-breach-clock", draw, w=9.6, h=YMAX * 0.1, ymax=YMAX)
