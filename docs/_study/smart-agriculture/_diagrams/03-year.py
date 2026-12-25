"""3장 5절: 민지네 농장의 벼, 콩, 딸기가 보내는 한 해."""
import datetime as dt

from _common import diagram, plt

LEFT, RIGHT = 11.5, 99.2                     # 1월 1일과 12월 31일이 놓이는 자리


def at(month, day):
    return LEFT + (RIGHT - LEFT) * (dt.date(2026, month, day) - dt.date(2026, 1, 1)).days / 364


ROWS = (                                      # 이름, 곳, 막대의 높이, 토막(시작, 끝, 색, 글), 표시(때, 글, 가로로 민 거리)
    ("벼", "논", 34.5, (
        ((4, 30), (5, 30), "chip", "모판"),
        ((5, 30), (7, 6), "green", "새끼치기"),
        ((7, 6), (7, 16), "chip", ""),
        ((7, 16), (8, 15), "green", "이삭 생김"),
        ((8, 15), (10, 5), "green", "여묾"),
    ), (((4, 30), "볍씨", 0), ((5, 30), "모내기", 0), ((7, 11), "중간물떼기", 0), ((8, 15), "이삭 패기", 0), ((10, 5), "벼 베기", 0))),
    ("콩", "밭", 21.0, (
        ((6, 20), (8, 2), "green", "몸 키우기"),
        ((8, 2), (9, 23), "green", "꼬투리와 알 채우기"),
        ((9, 23), (10, 22), "green", "여묾"),
    ), (((6, 20), "심기", 0), ((8, 2), "꽃", 0), ((10, 22), "콩 거두기", 0))),
    ("딸기", "온실", 7.5, (
        ((1, 1), (5, 31), "green", "날마다 따기"),
        ((5, 31), (9, 5), "chip", "비우고 소독, 모종 준비"),
        ((9, 5), (11, 25), "green", "자라서 꽃 피우기"),
        ((11, 25), (12, 31), "green", "따기"),
    ), (((9, 12), "옮겨 심기", -0.6), ((10, 20), "비닐 씌우기", 0.4), ((11, 25), "첫 수확", 0))),
)
GAPS = ((4.6, 13.6), (17.0, 27.1), (30.5, 40.6), (44.0, 46))


def draw(d):
    P, ax = d.P, d.ax
    x0, x1 = at(9, 5), at(10, 31)
    ax.add_patch(plt.Rectangle((x0, 1.6), x1 - x0, 44.4, facecolor=P["gray"], edgecolor="none", zorder=0))
    d.text((x0 + x1) / 2, 2.9, "네 가지 일이 겹친다", size=10.5, color=P["dim"])
    for m in range(1, 13):
        x = at(m, 1)
        for lo, hi in GAPS:                   # 달을 가르는 선은 글이 놓이는 높이를 비켜 간다
            ax.plot([x, x], [lo, hi], color=P["edge"], lw=0.6, alpha=0.45, zorder=1)
        nxt = at(m + 1, 1) if m < 12 else RIGHT
        d.text((x + nxt) / 2, 48, f"{m}월", size=11, color=P["dim"])
    for name, place, y, parts, marks in ROWS:
        d.text(5.4, y + 3.2, name, size=13, weight="bold")
        d.text(5.4, y + 0.2, place, size=10.5, color=P["dim"])
        for a, b, color, label in parts:
            xa, xb = at(*a), at(*b)
            ax.add_patch(plt.Rectangle((xa, y), xb - xa, 4.2, facecolor=P[color], edgecolor=P["edge"], lw=1.1, zorder=3))
            d.text((xa + xb) / 2, y + 2.0, label, size=10)
        for when, label, dx in marks:
            x = at(*when)
            ax.plot([x, x], [y + 4.2, y + 5.6], color=P["accent"], lw=1.4, zorder=4)
            ax.plot(x, y + 5.6, "o", ms=5.5, color=P["accent"], zorder=5)
            d.text(x + dx, y + 7.7, label, size=10.5)


diagram("03-year", draw, w=11, h=5.4, xmax=100, ymax=50)
