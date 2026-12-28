"""9장 1절: 주문한 순간은 하나인데 서울의 달력과 UTC의 달력에서 날짜가 다르다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

X0, HOUR = 13, 4.25          # 왼쪽 끝은 UTC로 21일 10시. 한 시간이 4.25칸이다
H = 5.6                      # 달력 띠의 높이


def at(utc_hour):
    """UTC로 21일의 몇 시인지(24를 넘으면 22일)를 x로 바꾼다."""
    return X0 + (utc_hour - 10) * HOUR


def strip(d, y, name, midnight, left, right, zero):
    P = d.P
    d.text(X0 - 2, y + H / 2, name, size=12, ha="right")
    for a, b, label, fill in ((10, midnight, left, "gray"), (midnight, 30, right, "blue")):
        d.ax.add_patch(Rectangle((at(a), y), at(b) - at(a), H, facecolor=P[fill], edgecolor=P["edge"], lw=1.2, zorder=2))
    d.text(at(10) + 1.5, y + H / 2, left, size=11.5, color=P["dim"], ha="left")
    d.text(at(30) - 1.5, y + H / 2, right, size=11.5, color=P["dim"], ha="right")
    d.text(at(midnight), y + zero, "0시", size=9.5, color=P["dim"])


def draw(d):
    P = d.P
    top, low = 20.4, 5.2
    strip(d, top, "서울", 15, "21일", "22일", H + 1.5)
    strip(d, low, "UTC", 24, "21일", "22일", -1.5)

    x = at(16)
    d.ax.plot([x, x], [low - 0.6, top + H + 3.6], color=P["accent"], lw=2.4, zorder=5)
    d.text(x + 1.3, top + H + 2.5, "주문한 순간", size=11.5, color=P["accent"], weight="bold", ha="left")
    d.text(x + 1.3, top + H / 2, "22일 01:00", size=12, weight="bold", ha="left")
    d.text(x + 1.3, low + H / 2, "21일 16:00", size=12, weight="bold", ha="left")

    # 두 자정 사이의 아홉 시간
    mid = (top + low + H) / 2 - 0.4
    d.arrow((at(15) + at(24)) / 2 + 13.6, mid, at(24), mid, color=P["orange"], lw=1.5)
    d.arrow((at(15) + at(24)) / 2 - 8.6, mid, at(15), mid, color=P["orange"], lw=1.5)
    d.text((at(15) + at(24)) / 2 + 2.5, mid, "아홉 시간 동안 날짜가 다르다", size=10.5, color=P["orange"])
    for a, y1, y2 in ((15, top, mid - 1.4), (24, low + H, mid + 1.4)):
        d.ax.plot([at(a)] * 2, [y1, y2], color=P["orange"], lw=1.0, ls=(0, (3, 3)), zorder=3)


diagram("09-one-instant", draw, w=10, h=3.2, xmax=100, ymax=32)
