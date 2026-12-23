"""CH30 1절 계정 잠금의 세 값: 임계값, 잠금 기간, 횟수를 되돌리는 시간 (light/dark PNG)."""
from _common import diagram


def tries(d, y, xs):
    P = d.P
    for i, x in enumerate(xs, 1):
        d.ax.text(x, y, str(i), fontsize=10, color=P["bg"], ha="center", va="center", zorder=8,
                  bbox=dict(boxstyle="circle,pad=0.3", fc=P["orange"], ec="none"))


def draw(d):
    P = d.P
    for y, head in ((26, "다섯 번\n틀리면"), (7, "세 번에서\n그만두면")):
        d.text(6, y + 5, head, size=11)
        d.ax.plot([13, 99], [y, y], color=P["edge"], lw=1.4, zorder=1)

    tries(d, 31, [16, 20, 24, 28, 32])
    d.box(36, 26.8, 34, 8.4, P["blue"], ec=P["accent"], lw=2.4)
    d.text(53, 31, "잠금 기간 60분\n맞는 비밀번호도 거절된다", size=10.5)
    d.box(71.5, 26.8, 27, 8.4, P["gray"])
    d.text(85, 31, "저절로 풀린다\n횟수도 0이다", size=10.5)
    for x, s in ((16, "09:00"), (32, "09:04"), (71, "10:04")):
        d.text(x, 23.4, s, size=10, color=P["dim"])

    tries(d, 12, [16, 20, 24])
    d.box(28, 7.8, 34, 8.4, P["gray"])
    d.text(45, 12, "되돌리는 시간 60분\n3번 틀린 것을 기억한다", size=10.5)
    d.box(63.5, 7.8, 35, 8.4, P["gray"])
    d.text(81, 12, "횟수가 0으로 돌아간다", size=10.5)
    for x, s in ((16, "09:00"), (24, "09:02"), (63, "10:02")):
        d.text(x, 4.4, s, size=10, color=P["dim"])


diagram("30-lockout", draw, w=10.5, h=4, ymax=39)
