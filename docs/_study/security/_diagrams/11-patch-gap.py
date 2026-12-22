"""고친 판이 나온 날부터 뚫린 날까지, 사이사이에 온 알림 (light/dark PNG). 가로는 실제 달 수에 맞췄다."""
from _common import diagram

START = (2017, 10)
END = (2025, 8)


def draw(d):
    P = d.P
    left, right, y, h = 6, 94, 7.6, 3.4
    total = (END[0] - START[0]) * 12 + END[1] - START[1]

    def x(year, month):
        return left + (right - left) * ((year - START[0]) * 12 + month - START[1]) / total

    d.box(left, y, right - left, h, P["brown"], r=0.02)
    d.text((left + right) / 2, y + h / 2, "빠진 한 대의 구멍이 열려 있던 7년 10개월", size=11)

    def mark(at, label, up=True, color="edge", ha="center", dx=0.0):
        y1, y2 = (y + h, y + h + 2.6) if up else (y, y - 2.6)
        d.ax.plot([at, at], [y1, y2], color=P[color], lw=1.6, zorder=2)
        d.text(at + dx, y2 + (1.9 if up else -1.9), label, size=10, ha=ha)

    mark(x(2017, 10), "2017년 10월\n고친 판이 나왔다", color="accent", ha="left", dx=-0.6)
    mark(x(2018, 1), "2018년 1월\n업데이트하라는 권고", up=False, ha="left", dx=-0.6)
    mark(x(2022, 2), "2022년 2월\n실제로 악용되는 목록에 올랐다")
    for month in (8, 10):
        d.ax.plot([x(2024, month)] * 2, [y, y - 2.6], color=P["edge"], lw=1.6, zorder=2)
    d.text(x(2024, 9), y - 4.5, "2024년 8월과 10월\n공격을 조심하라는 경고", size=10)
    mark(x(2025, 8), "2025년 8월\n뚫렸다", color="orange")


diagram("11-patch-gap", draw, w=10.4, h=2.1, ymax=18.6)
