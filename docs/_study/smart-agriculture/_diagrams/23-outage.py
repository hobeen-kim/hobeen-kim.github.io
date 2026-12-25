"""23장 5절: 1월의 새벽 0시에 난방이 멎은 온실(모형으로 셈한 예시 자료).

핀 꽃이 상하는 온도 -1.1 °C(30 °F)는 버지니아공대 SPES-841(2026)의 표에서 옮겼다.
"""
from importlib import import_module

import numpy as np

from _common import diagram

model = import_module("23-three-rules")


def cool(per_area, hours=5.0):                # 난방 없이 식어 가는 온도
    leak = per_area * model.COVER + model.LEAK * model.AIR / 3600 * 1206
    t, out = 8.0, []
    for k in range(int(hours * 360) + 1):
        out.append((k / 360, t))
        t -= leak * (t - model.weather(k / 360)[0]) / model.STORE * 10
    return np.array(out)


def draw(d):
    P = d.P
    ax = d.chart("전기가 나간 뒤 지난 시간", "온실 온도(°C)", rect=(0.075, 0.135, 0.745, 0.83), xlim=(0, 4.5), ylim=(-4.2, 8.6),
                 xticks=range(5), yticks=(-4, -2, 0, 2, 4, 6, 8))
    ax.set_xticklabels([f"{h}시간" for h in range(5)])
    for level, label in ((5, "5 °C 온도 경보"), (-1.1, "핀 꽃이 상하는\n온도(-1.1 °C)")):
        ax.axhline(level, color=P["dim"], lw=1.2, ls=(0, (4, 3)), zorder=1)
        ax.text(4.58, level, label, color=P["dim"], fontsize=10.5, va="center", clip_on=False)
    for per_area, color, name, (x, y) in ((model.U_NIGHT, "accent", "보온커튼을 친 온실", (1.72, 3.35)),
                                          (model.U_DAY, "orange", "커튼이 걷힌 온실", (0.1, 0.9))):
        curve = cool(per_area)
        ax.plot(curve[:, 0], curve[:, 1], color=P[color], lw=2.6, zorder=3)
        zero = curve[np.argmax(curve[:, 1] <= 0), 0]
        ax.plot(zero, 0, "o", ms=8, color=P[color], zorder=4)
        ax.annotate(f"0 °C까지 {zero:.1f}시간", (zero, 0), (zero + 0.16, 0.55), color=P["text"], fontsize=11, va="center")
        ax.text(x, y, name, color=P[color], fontsize=11.5, va="center")
    ax.text(4.42, 8.1, "예시 자료(모형으로 셈한 값)", color=P["dim"], fontsize=10, ha="right", va="center")


diagram("23-outage", draw, w=10.6, h=4.9)
