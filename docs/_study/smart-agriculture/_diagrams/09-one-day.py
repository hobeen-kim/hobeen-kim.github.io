"""9장 4절: 답을 아는 하루에 세 가지 검사를 돌린 결과.

자료와 검사는 본문의 코드와 같다(numpy 2.5.0, 시드 7). 4월 중순의 하루를 본떠 10분마다 144개를 만들고
2동의 값에 오류 넷을 심었다. 09-threshold.py가 이 파일의 자료와 검사를 불러 쓴다.
"""
import numpy as np

from _common import diagram

rng = np.random.default_rng(7)
n = 144
hour = np.arange(n) / 6
sun = np.clip(np.sin((hour - 6) / 13 * np.pi), 0, None) * ((hour >= 6) & (hour <= 19))


def greenhouse(gap):
    base = 12 + 15 * np.roll(sun, 3) ** 1.2 + np.cos((hour - 15) / 24 * 2 * np.pi)
    return base + gap + np.cumsum(rng.normal(0, 0.05, n)) * 0.5


def sensor(felt):
    return np.round(felt + rng.normal(0, 0.12, n), 1)


real, drift = greenhouse(0), np.zeros(n)
drift[114:138] = np.linspace(0.25, 4.5, 24)
house2 = sensor(real + drift)
house2[20] = -40.0
house2[57] += 7
house2[84:96] = house2[84]
house1, house3 = sensor(greenhouse(0.3)), sensor(greenhouse(-0.2))
houses = np.array([house1, house2, house3])
planted = np.zeros(n, bool)
planted[[20, 57]] = planted[84:96] = planted[114:138] = True


def check(houses, k, low=-20, high=55, step=3, same=6, apart=2):
    x, middle = houses[k], np.median(houses, axis=0)
    mark = []
    for i, v in enumerate(x):
        before, after = x[max(i - 1, 0)], x[min(i + 1, len(x) - 1)]
        runs = [x[j:j + same] for j in range(max(i - same + 1, 0), i + 1)]
        if not low < v < high:
            mark.append("범위")
        elif min(v - before, v - after) > step or max(v - before, v - after) < -step:
            mark.append("튐")
        elif any(len(r) == same and len(set(r)) == 1 for r in runs):
            mark.append("굳음")
        elif abs(v - middle[i]) > apart:
            mark.append("이웃")
        else:
            mark.append("정상")
    return np.array(mark)


def draw(d):
    P = d.P
    mark = check(houses, 1)
    good, missed = mark == "정상", (mark == "정상") & planted
    ax = d.chart("", "온실 안 온도(°C)", rect=(0.065, 0.09, 0.915, 0.875), xlim=(0, 24), ylim=(5, 32.5),
                 xticks=range(0, 25, 3), yticks=[5, 10, 15, 20, 25, 30])
    ax.set_xticklabels([f"{x}시" for x in range(0, 25, 3)])
    for other in (house1, house3):
        ax.plot(hour, other, color=P["dim"], lw=1.2, ls=(0, (4, 3)), zorder=2)
    ax.plot(hour, np.where(good & ~missed, house2, np.nan), color=P["accent"], lw=2.6, zorder=3)
    ax.plot(hour[missed], house2[missed], "o", ms=5.5, color=P["violet"], zorder=4)
    out = ~good & (mark != "범위")
    ax.plot(hour[out], house2[out], "o", ms=5.5, color=P["orange"], zorder=5)
    ax.annotate("", (hour[20], 5.2), (hour[20], 8.6), arrowprops=dict(arrowstyle="-|>", color=P["orange"], lw=2), zorder=5)
    for x, y, label, ha in ((3.62, 7.0, "범위: 영하 40도(그림 밖)", "left"), (9.25, 29.0, "튐", "right"), (15.0, 29.0, "굳음", "center"),
                            (22.0, 17.4, "이웃: 10개", "center")):
        ax.text(x, y, label, color=P["orange"], fontsize=12, ha=ha, va="center")
    ax.text(18.7, 10.6, "표시 없이 지나간 14개", color=P["violet"], fontsize=12, ha="right", va="center")
    ax.text(12.6, 22.6, "굵은 선이 2동", color=P["accent"], fontsize=12, ha="center", va="center")
    ax.text(12.6, 20.8, "점선은 1동과 3동", color=P["dim"], fontsize=11, ha="center", va="center")
    ax.text(23.9, 31.6, "예시 자료", color=P["dim"], fontsize=10, ha="right", va="center")


if __name__ == "__main__":
    diagram("09-one-day", draw, w=11.4, h=5.4)
