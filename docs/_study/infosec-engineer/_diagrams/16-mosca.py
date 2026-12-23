"""CH16 1절 모스카의 부등식: 바꾸는 5년과 지켜야 할 20년이 양자컴퓨터까지 남은 15년을 넘는다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 10.8, 30.5
START, SWITCH, KEEP, LEFT = 2026, 5, 20, 15
OVER = SWITCH + KEEP - LEFT
assert OVER == 10
X0, X1 = 12.5, 96.5                                # 2026년과 2051년의 자리
SPAN = SWITCH + KEEP


def x(year):
    return X0 + (X1 - X0) * (year - START) / SPAN


def draw(d):
    P, ax = d.P, d.ax

    def bar(y, a, b, s, color, ec=None, lw=1.3, mid=None):
        d.box(x(a), y, x(b) - x(a), 5.4, P[color], ec=ec, lw=lw)
        d.text(x(mid or (a + b) / 2), y + 2.7, s, size=11)

    broken = START + LEFT
    bar(20, START, START + SWITCH, "바꾸는 데 5년", "gray")
    bar(20, START + SWITCH, START + SPAN, "2031년의 계약서를 20년 지킨다", "green", mid=START + 10)
    bar(12, START, broken, "양자컴퓨터까지 15년(어림한 값)", "purple")
    bar(12, broken, START + SPAN, "10년이 드러난다", "brown", ec=P["orange"], lw=2.4)
    d.text(X0 - 1.6, 22.7, "새싹농장", size=11, ha="right")
    d.text(X0 - 1.6, 14.7, "공격자", size=11, ha="right")
    ax.plot([X0, X1], [7.4, 7.4], color=P["edge"], lw=1.4)
    for year in (START, START + SWITCH, broken, START + SPAN):
        ax.plot([x(year)] * 2, [6.7, 8.1], color=P["edge"], lw=1.4)
        d.text(x(year), 4.4, f"{year}년", size=10.5, color=P["dim"])
    ax.plot([x(broken)] * 2, [8.1, 27.2], color=P["orange"], lw=1.4, ls="--", zorder=6)


diagram("16-mosca", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
