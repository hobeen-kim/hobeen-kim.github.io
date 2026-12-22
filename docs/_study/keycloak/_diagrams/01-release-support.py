"""CH01 4절 판마다 고쳐 주는 기간 (light/dark PNG).

날짜는 GitHub 릴리스와 Keycloak 27 예고 글에서 2026-12-22에 확인했다. 새 마이너 판이 나오면 앞 판의 지원이 끝난다.
"""
from datetime import date

from _common import diagram

RELEASES = [
    ("26.0", date(2024, 10, 4)), ("26.1", date(2025, 1, 15)), ("26.2", date(2025, 4, 11)),
    ("26.3", date(2025, 7, 2)), ("26.4", date(2025, 9, 30)), ("26.5", date(2026, 1, 6)),
    ("26.6", date(2026, 4, 8)), ("26.7", date(2026, 7, 9)), ("26.8", date(2026, 10, 1)),
]
END_26 = date(2027, 9, 30)
NEXT = date(2027, 3, 15)      # 27은 "2027년 3월"까지만 알려졌다
START, STOP = date(2024, 9, 1), date(2027, 11, 15)
TODAY = date(2026, 12, 22)
LEFT, RIGHT, ROW = 10, 98, 3.9


def x(day):
    return LEFT + (RIGHT - LEFT) * (day - START).days / (STOP - START).days


def draw(d):
    P = d.P
    top = ROW * (len(RELEASES) + 1) + 6.4
    for year in (2025, 2026, 2027):
        for month in (1, 7):
            day = date(year, month, 1)
            d.ax.plot([x(day)] * 2, [5, top], color=P["edge"], lw=0.8 if month == 1 else 0.5,
                      ls="-" if month == 1 else ":", zorder=1)
            d.text(x(day), 3, f"{year}년 {month}월", size=9.4, color=P["dim"])
    for i, (name, start) in enumerate(RELEASES):
        end = RELEASES[i + 1][1] if i + 1 < len(RELEASES) else END_26
        y, last = top - ROW * (i + 1) + 0.4, i + 1 == len(RELEASES)
        d.box(x(start), y, x(end) - x(start), 2.7, P["purple"], ec=P["accent"] if last else None, lw=1.8 if last else 1.2)
        d.text(LEFT - 1.5, y + 1.35, name, size=11, ha="right")
        d.text(x(end) + 1, y + 1.35, f"{(end - start).days}일", size=9.6, color=P["dim"], ha="left")
    y = top - ROW * (len(RELEASES) + 1) + 0.4
    d.ax.plot([x(NEXT), RIGHT + 0.5], [y + 1.35] * 2, color=P["accent"], lw=2.2, ls=(0, (3, 2)), zorder=4)
    d.text(LEFT - 1.5, y + 1.35, "27", size=11, ha="right")
    d.ax.text(x(NEXT) - 1, y + 1.35, "2027년 3월 예정", fontsize=9.6, color=P["dim"], ha="right", va="center",
              zorder=6, bbox=dict(boxstyle="square,pad=0.15", fc=P["bg"], ec="none"))
    d.ax.plot([x(TODAY)] * 2, [y + ROW - 0.6, top + 0.2], color=P["orange"], lw=1.6, zorder=5)
    d.text(x(TODAY), top + 1.8, "이 글을 쓴 날", size=9.8, color=P["orange"])


diagram("01-release-support", draw, w=10.6, h=5.2, ymax=49)
