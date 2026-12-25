"""24장 5절: 쌓인 빛이 200 J/㎠에 닿을 때마다 한 번 준다(예시 자료).

1월 말의 낮(7시 30분~17시 30분)을 사인 곡선의 반쪽으로 보았다. 해가 뜨고 한 시간 뒤부터 센다.
"""
import numpy as np

from _common import diagram

RISE, SET = 7.5, 17.5
START, STOP = RISE + 1.0, SET - 2.0
STEP = 200


def total(day_sum):
    """그날 쌓인 빛 [J/㎠]. 물을 주는 시간(START~STOP)에 day_sum이 쌓이도록 맞춘다."""
    h = np.linspace(START, STOP, 1200)
    c = -np.cos(np.pi * (h - RISE) / (SET - RISE))
    return h, day_sum * (c - c[0]) / (c[-1] - c[0])


def draw(d):
    P = d.P
    ax = d.chart("하루의 시각", "그날 쌓인 빛(J/㎠)", rect=(0.09, 0.15, 0.80, 0.78),
                 xlim=(8, 16.4), ylim=(0, 1090), xticks=[9, 11, 13, 15],
                 yticks=[0, 200, 400, 600, 800, 1000], grid=True)
    ax.set_xticklabels(["오전 9시", "오전 11시", "오후 1시", "오후 3시"])
    for day_sum, color, name, ny in ((1001, "accent", "맑은 날\n5번, 200 mL", 1000), (250, "orange", "흐린 날\n1번, 40 mL", 250)):
        h, s = total(day_sum)
        ax.plot(h, s, color=P[color], lw=2.6, zorder=3)
        marks = [float(np.interp(k, s, h)) for k in range(STEP, int(day_sum) + 1, STEP)]
        print(name.replace("\n", " "), [f"{int(m)}:{int(m % 1 * 60):02d}" for m in marks])
        ax.plot(marks, [STEP * (i + 1) for i in range(len(marks))], "o", ms=10, color=P[color], mec=P["bg"], mew=1.6, zorder=4)
        ax.text(15.72, ny, name, color=P[color], fontsize=11.5, ha="left", va="center", clip_on=False, linespacing=1.3)
    ax.text(8.15, 1045, "점: 40 mL를 주는 때", color=P["text"], fontsize=11, ha="left", va="center")
    ax.text(14.9, 60, "예시 자료", color=P["dim"], fontsize=10, ha="right", va="center")


if __name__ == "__main__":
    diagram("24-light-sum", draw, w=10.6, h=4.7)
