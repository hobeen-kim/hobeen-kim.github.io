"""지어낸 활동 기록에 두 규칙을 돌렸을 때 날마다 울린 횟수 (light/dark PNG).

값은 2026-10-22부터 12-21까지 61일 치이고, 본문 5절의 두 규칙을 실제로 돌려 센 것이다.
"""
from datetime import date

from _common import diagram

EVERYONE = [1, 2, 0, 0, 2, 0, 6, 6, 4, 0, 0, 1, 2, 3, 2, 3, 1, 0, 3, 1, 7, 4, 4, 0, 0, 4, 3, 3, 5, 2,
            0, 0, 2, 1, 4, 5, 3, 0, 0, 1, 3, 4, 3, 0, 0, 0, 4, 2, 1, 1, 1, 0, 0, 1, 3, 3, 0, 5, 0, 0, 5]
MACHINES = [0] * 61
FIRST = date(2026, 10, 22)
CHANGES = {(date(2026, 11, 18) - FIRST).days: "나가는 주소를\n바꾼 날", (date(2026, 12, 3) - FIRST).days: "새 기능을\n배포한 날"}
for day in CHANGES:
    MACHINES[day] = 1
MACHINES[60] = 7      # 수상한 일을 심은 날


def draw(d):
    P, ax = d.P, d.ax
    left, step, unit = 19.0, 1.29, 1.12

    def row(y0, name, what, values, colors):
        d.text(1.0, y0 + 5.0, name, size=11.4, ha="left", weight="bold")
        d.text(1.0, y0 + 2.2, what, size=9.6, ha="left", color=P["dim"])
        ax.plot([left - 0.6, left + step * 61], [y0, y0], color=P["edge"], lw=1.1)
        for i, v in enumerate(values):
            if v:
                ax.bar(left + step * (i + 0.5), v * unit, width=step * 0.72, bottom=y0, color=colors(i), zorder=3)

    planted = lambda i, other: P["orange"] if i == 60 else P[other]
    row(18.6, "첫 규칙", "누구든 처음 보는 주소", EVERYONE, lambda i: planted(i, "dim"))
    row(5.2, "고친 규칙", "프로그램의 낯선 곳과 일", MACHINES, lambda i: planted(i, "accent"))
    d.text(left + step * 20.5, 18.6 + 7 * unit + 1.5, "7번", size=9.4)
    d.text(left + step * 60.5, 18.6 + 5 * unit + 1.5, "5번", size=9.4)
    for i, label in CHANGES.items():
        d.text(left + step * (i + 0.5), 5.2 + unit + 2.3, label, size=9.4)
    d.text(left + step * 57.2, 5.2 + 7 * unit + 2.2, "수상한 일을\n심은 날: 7번", size=9.4)
    for i, label in ((0, "10월 22일"), (27, "11월 18일"), (42, "12월 3일"), (60, "12월 21일")):
        d.text(left + step * (i + 0.5), 3.2, label, size=9.4, color=P["dim"])


diagram("27-two-rules", draw, w=11, h=3.1, ymax=29.5)
