"""3장 2절: 심은 날마다 쌓이는 온도와 꽃이 피는 자리.

기온은 기상청이 전주에서 잰 2025년의 하루 평균 기온(6월 2일~9월 10일)이다. 꽃이 필 때까지 쌓인 온도는
이재은 등 2019의 표 3에서 대원콩의 값을 옮겼다(1,318, 1,177, 1,074).
"""
import datetime as dt

from _common import diagram

TEMPS = [
    19.9, 19.9, 20.4, 21.6, 23.3, 24.6, 24.8, 24.9, 22.7, 22.6, 24.7, 21.5, 24.1, 26.4, 25.1, 25.5, 26.2, 27.2, 25.7, 21.1,
    22.6, 24.6, 22.3, 22.6, 24.0, 27.2, 28.6, 28.9, 29.5, 29.5, 29.6, 29.0, 28.1, 28.6, 29.0, 29.3, 29.2, 30.9, 30.6, 30.6,
    29.2, 25.5, 23.7, 23.1, 23.5, 23.8, 26.0, 24.7, 28.7, 27.6, 29.0, 29.3, 29.9, 30.5, 31.3, 31.8, 30.5, 30.7, 30.7, 30.9,
    30.5, 30.9, 27.1, 28.0, 28.9, 28.6, 27.2, 26.2, 25.0, 26.7, 24.4, 24.0, 28.3, 28.7, 29.0, 28.7, 28.8, 29.4, 29.3, 29.4,
    29.8, 29.6, 29.6, 30.2, 30.4, 26.1, 27.6, 28.2, 29.1, 29.4, 27.3, 27.4, 25.8, 27.4, 27.1, 28.1, 27.7, 25.0, 22.4, 21.1,
    24.2,
]
JUNE1 = dt.date(2025, 6, 1)


def day(month, date):
    return (dt.date(2025, month, date) - JUNE1).days


def climb(start, target):
    """start(6월 1일부터 센 날)에 심어 target에 닿을 때까지의 (날, 쌓인 온도). 마지막 점은 닿은 순간이다."""
    xs, ys = [start], [0.0]
    while ys[-1] < target:
        warm = TEMPS[xs[-1]]
        part = min((target - ys[-1]) / warm, 1)
        ys.append(ys[-1] + warm * part)
        xs.append(xs[-1] + part)
        if part < 1:
            break
    return xs, ys


BEANS = (                                     # 심은 날, 꽃이 핀 온도, 색, 이름을 적을 자리
    (day(6, 1), 1318, "accent", "6월 1일에 심은 콩", (25, 760, "right")),
    (day(6, 20), 1177, "orange", "6월 20일에 심은 콩", (43, 470, "left")),
    (day(7, 20), 1074, "violet", "7월 20일에 심은 콩", (72, 330, "left")),
)


def draw(d):
    P = d.P
    bloom = [climb(start, target)[0][-1] for start, target, *_ in BEANS]
    late_x, late_y = climb(BEANS[2][0], 1318)               # 1,318을 기다리면 9월 5일까지 간다
    ax = d.chart("", "심은 다음 날부터 쌓인 온도(°C)", rect=(0.085, 0.105, 0.885, 0.85), xlim=(-2, 104), ylim=(0, 1530),
                 xticks=[day(6, 1), day(6, 20), day(7, 20), bloom[1], bloom[2], late_x[-1]], yticks=[0, 300, 600, 900, 1200])
    ax.set_xticklabels(["6월 1일", "6월 20일", "7월 20일", "8월 2일", "8월 27일", "9월 5일"])
    ax.set_yticklabels(["0", "300", "600", "900", "1,200"])
    ax.plot([bloom[0], late_x[-1]], [1318, 1318], color=P["dim"], lw=1.2, ls=(0, (4, 3)), zorder=1)
    ax.plot(late_x, late_y, color=P["violet"], lw=1.6, ls=(0, (2, 2)), zorder=2)
    for (start, target, color, label, (tx, ty, ha)), x in zip(BEANS, bloom):
        ax.plot(*climb(start, target), color=P[color], lw=2.4, zorder=3)
        ax.plot(x, target, "o", ms=10, color=P[color], mec=P["bg"], mew=1.6, zorder=5)
        ax.text(x - 1.8, target + 26, f"{target:,}", color=P[color], fontsize=11.5, ha="right", va="bottom")
        ax.text(tx, ty, label, color=P[color], fontsize=11.5, ha=ha, va="center")
    for x, top in ((bloom[1], 1177), (bloom[2], 1074), (late_x[-1], 1318)):
        ax.plot([x, x], [0, top], color=P["edge"], lw=0.9, ls=(0, (2, 3)), zorder=1)
    ax.annotate("", (late_x[-1], 120), (bloom[2], 120), arrowprops=dict(arrowstyle="<|-|>", color=P["dim"], lw=1.4, shrinkA=0, shrinkB=0))
    ax.text((late_x[-1] + bloom[2]) / 2, 150, "아흐레", color=P["text"], fontsize=11.5, ha="center", va="bottom")
    ax.text(late_x[-1] - 5, 1342, "온도만 센다면 모두 이 높이에서 피어야 한다", color=P["dim"], fontsize=10.5, ha="right", va="bottom")
    ax.text(0, 1440, "동그라미: 시험에서 꽃이 핀 온도", color=P["text"], fontsize=11, ha="left", va="center")


diagram("03-heat-sum", draw, w=11, h=5.4)
