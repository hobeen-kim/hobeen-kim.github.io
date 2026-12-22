"""티빙의 2026년 5월 31일: 보안팀이 안 때부터 자료가 나가기 시작한 때까지 (light/dark PNG).

때는 정부 조사단의 발표를 따랐다.
"""
from _common import diagram

X0, HOUR0, STEP = 14.0, 9.0, 5.55   # 아침 9시가 왼쪽 끝


def pos(hour, minute=0):
    return X0 + (hour + minute / 60 - HOUR0) * STEP


def draw(d):
    P, ax = d.P, d.ax
    axis = 10.6
    know, room, start, end = pos(10, 10), pos(15, 9), pos(19), pos(22, 20)
    ax.plot([X0, pos(24)], [axis, axis], color=P["edge"], lw=1.3, zorder=1)
    for h in (9, 12, 15, 18, 21, 24):
        ax.plot([pos(h)] * 2, [axis - 0.5, axis + 0.5], color=P["edge"], lw=1.1, zorder=1)
        d.text(pos(h), axis - 1.9, f"{h}시", size=9.2, color=P["dim"])
    d.text(1.5, axis + 7.2, "회사", size=11, ha="left", weight="bold")
    d.text(1.5, 3.4, "공격자", size=11, ha="left", weight="bold")

    # 회사가 한 일
    for x, w, label in ((know, 24, "10시 10분\n키를 빼앗긴 것 같다고\n보안팀에 전해졌다"), (room, 20, "15시 9분\n대표까지 모인\n대응 통로를 열었다")):
        ax.plot([x, x], [axis, axis + 3.6], color=P["accent"], lw=1.6, zorder=1)
        ax.scatter([x], [axis], s=42, color=P["accent"], linewidths=0, zorder=3)
        d.box(x - 1.2, axis + 3.6, w, 7.2, P["bg"], ec=P["accent"], lw=1.7)
        d.text(x - 1.2 + w / 2, axis + 7.2, label, size=9.8)

    # 아홉 시간
    y = axis + 13.4
    d.arrow(know, y, start, y, color=P["dim"], style="<|-|>", lw=1.5)
    for x in (know, start):
        ax.plot([x, x], [axis, y + 0.9], color=P["dim"], lw=1.0, ls=(0, (3, 2.6)), zorder=0.5)
    d.text((know + start) / 2, y + 1.9, "여덟 시간 50분", size=10.8, weight="bold")

    # 공격자가 한 일
    d.box(start, 0.7, end - start, 5.4, P["brown"], ec=P["orange"], lw=2.0)
    d.text((start + end) / 2, 3.4, "다른 키로\n24GB를 빼냈다", size=9.8)
    for x in (start, end):
        ax.plot([x, x], [6.1, axis], color=P["orange"], lw=1.3, ls=(0, (3, 2.4)), zorder=1)


diagram("28-tving-last-day", draw, w=11, h=2.95, ymax=27.2)
