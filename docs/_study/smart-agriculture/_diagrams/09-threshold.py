"""9장 4절: 이웃 검사의 문턱을 바꾸면 무엇이 언제 걸리나. 자료와 검사는 09-one-day.py의 것이다.

줄마다 초록은 서서히 틀어진 2동의 값을 맞게 잡은 때, 주황은 세 동의 멀쩡한 값이 헛걸린 때다.
"""
import runpy
from pathlib import Path

import numpy as np

from _common import diagram

day = runpy.run_path(str(Path(__file__).with_name("09-one-day.py")))
hour, planted = day["hour"], day["planted"]


def draw(d):
    P = d.P
    ax = d.chart("", "", rect=(0.09, 0.10, 0.68, 0.80), xlim=(0, 24), ylim=(-0.6, 3.7), xticks=range(0, 25, 3), yticks=[])
    ax.set_xticklabels([f"{x}시" for x in range(0, 25, 3)])
    ax.axvspan(19, 23, color=P["gray"], zorder=0)
    ax.text(21, 3.98, "2동이 서서히\n틀어진 동안", color=P["dim"], fontsize=10.5, ha="center", va="center")
    for row, apart in enumerate((3, 2, 1, 0.5)):
        near = [day["check"](day["houses"], k, apart=apart) == "이웃" for k in range(3)]
        caught, false = near[1] & planted, [near[0], near[1] & ~planted, near[2]]
        wrong = int(np.sum(false))
        ax.plot([0, 24], [row, row], color=P["edge"], lw=0.8, zorder=1)
        ax.vlines(hour[np.any(false, axis=0)], row - 0.27, row + 0.27, color=P["orange"], lw=2.6, zorder=2)
        ax.vlines(hour[caught], row - 0.27, row + 0.27, color=P["accent"], lw=2.6, zorder=3)
        first = hour[caught][0]
        clock = f"{int(first)}시 {round(first % 1 * 60)}분" if round(first % 1 * 60) else f"{int(first)}시"
        print(apart, clock, int(caught.sum()), wrong)
        ax.text(-0.35, row, f"{apart} °C", color=P["text"], fontsize=12.5, ha="right", va="center")
        ax.text(24.5, row + 0.17, f"{clock}에 잡는다", color=P["accent"], fontsize=11.5, ha="left", va="center")
        ax.text(24.5, row - 0.2, f"헛짚은 값 {wrong}개", color=P["orange"] if wrong else P["dim"], fontsize=11.5, ha="left", va="center")
    ax.text(-0.35, 3.98, "문턱", color=P["dim"], fontsize=11, ha="right", va="center")
    ax.text(31.2, -0.62, "예시 자료", color=P["dim"], fontsize=10, ha="right", va="center")


diagram("09-threshold", draw, w=11.4, h=4.6)
