"""6장 4절: 잿빛곰팡이병이 딸기 꽃을 뚫는 데 걸리는 젖은 시간.

식과 계수는 노스캐롤라이나주립대 농업기술센터의 딸기 병 예측 모형(GIM, 잿빛곰팡이병)이다.
가장 낮은 온도 6, 알맞은 온도 20.5, 가장 높은 온도 40도, 젖은 시간은 8시간부터 18시간까지.
두 점은 민지네 온실의 예시다.
"""
import numpy as np

from _common import diagram

TMIN, TOPT, TMAX, WMIN, WMAX = 6, 20.5, 40, 8, 18
A = np.log(2) / np.log((TMAX - TMIN) / (TOPT - TMIN))


def need(t):
    """이 온도에서 꽃 다섯에 하나꼴로 감염되는 데 걸리는 젖은 시간."""
    x = ((t - TMIN) / (TOPT - TMIN)) ** A
    return WMIN / (2 * x - x * x)


def draw(d):
    P = d.P
    ax = d.chart("젖어 있는 동안의 평균 온도(°C)", "잎과 꽃이 젖어 있는 시간", rect=(0.08, 0.145, 0.88, 0.80),
                 xlim=(5, 28), ylim=(0, 19.5), xticks=[5, 10, 15, 20, 25], yticks=[0, 4, 8, 12, 16])
    t = np.linspace(8.65, 28, 300)
    w = need(t)
    ax.fill_between(t, w, 19.5, color=P["purple"], alpha=0.75, lw=0, zorder=1)
    ax.fill_between([5, t[0]], 18, 19.5, color=P["bg"], lw=0, zorder=1)
    ax.plot(t, w, color=P["accent"], lw=2.8, zorder=3)
    ax.text(20.5, 15.4, "꽃 다섯 송이에 하나 넘게 감염된다", color=P["text"], fontsize=13, ha="center", va="center")
    ax.text(20.5, 4.6, "그보다 적게 감염된다", color=P["text"], fontsize=13, ha="center", va="center")

    for y, dx, side, label, color in ((13, 0.5, "left", "아홉 시까지 젖어 있던 밤", "orange"), (10, -0.5, "right", "여섯 시에 말린 밤", "violet")):
        ax.plot([12], [y], "o", ms=10, color=P[color], zorder=5)
        ax.text(12 + dx, y, label, color=P["text"], fontsize=11, ha=side, va="center", zorder=5)
    ax.text(27.8, 0.7, "두 밤은 예시 자료", color=P["dim"], fontsize=10, ha="right", va="center")
    ax.annotate("", (12, 10.45), (12, 12.55), arrowprops=dict(arrowstyle="-|>", color=P["dim"], lw=1.4), zorder=4)


if __name__ == "__main__":
    print({t: round(float(need(t)), 1) for t in (8, 10, 12, 15, 20, 25)})
    diagram("06-wet-hours", draw, w=10.4, h=5.0)
