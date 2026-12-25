"""17장 3절: 콤바인 한 대가 한 철 동안 남긴 냉각수 온도(예시 자료). 하루의 값은 흔들리고 일주일 평균은 먼저 오른다."""
import numpy as np

from _common import diagram

USUAL, LAMP, STEP = 88, 105, 3                   # 평소 온도, 경고등 [C], 평소보다 이만큼 높으면 알린다
START = 28                                       # 이날부터 서서히 뜨거워진다


def data():
    rng = np.random.default_rng(17)
    day = np.arange(1, 53)
    rise = 0.0295 * np.clip(day - START, 0, None) ** 2
    temp = USUAL + rise + rng.normal(0, 1.1, len(day))
    week = np.array([temp[max(0, i - 6):i + 1].mean() for i in range(len(day))])
    return day, temp, week


def notice():
    day, temp, week = data()
    first = int(day[6:][week[6:] > USUAL + STEP][0])
    return first, int(day[temp >= LAMP][0]) if (temp >= LAMP).any() else None


def draw(d):
    P = d.P
    day, temp, week = data()
    first, lamp = notice()
    ax = d.chart("벼를 벤 날(일째)", "냉각수 온도(°C)", rect=(0.075, 0.15, 0.905, 0.80), xlim=(0, 60), ylim=(82, 109),
                 xticks=[0, 10, 20, 30, 40, 50], yticks=[85, 90, 95, 100, 105])
    ax.plot([0, 60], [LAMP, LAMP], color=P["orange"], lw=1.8, ls=(0, (4, 3)), zorder=2)
    ax.text(1, LAMP + 0.7, "경고등이 켜지는 온도", fontsize=11.5, color=P["orange"], ha="left", va="bottom")
    ax.plot([0, 60], [USUAL + STEP] * 2, color=P["dim"], lw=1.3, ls=(0, (2, 2.5)), zorder=2)
    ax.text(1, USUAL + STEP + 0.6, "평소보다 3도 높은 선", fontsize=11, color=P["dim"], ha="left", va="bottom")
    ax.scatter(day, temp, s=20, color=P["edge"], zorder=3)
    ax.plot(day[6:], week[6:], color=P["accent"], lw=2.8, zorder=4)
    ax.scatter([first], [week[first - 1]], s=95, facecolor=P["bg"], edgecolor=P["accent"], lw=2.4, zorder=5)
    ax.annotate(f"{first}일째: 평균이 선을 넘는다", (first, week[first - 1] - 0.5), (first + 2.5, 85.2), fontsize=11.5, color=P["accent"],
                ha="left", va="center", arrowprops=dict(arrowstyle="-", color=P["accent"], lw=1.2, shrinkB=5))
    ax.scatter([lamp], [temp[lamp - 1]], s=95, color=P["orange"], zorder=5)
    ax.text(lamp - 1.2, temp[lamp - 1] + 0.3, f"{lamp}일째: 논에서 멈춘다", fontsize=11.5, color=P["orange"], ha="right", va="center")
    ax.text(9, 84.2, "점은 하루, 선은 일주일 평균", fontsize=11, color=P["dim"], ha="left", va="center")
    ax.text(59.8, 82.6, "예시 자료", fontsize=10.5, color=P["dim"], ha="right", va="bottom")


if __name__ == "__main__":
    print("알아챈 날, 멈춘 날:", notice())
    diagram("17-coolant-trend", draw, w=10, h=4.4)
