"""22장 3절: 문을 닫은 겨울 온실의 이산화탄소(모형으로 셈한 예시 자료).

온실 한 동의 공기 1,855 m3와 바닥 640 m2. 작물은 한낮 볕(550 W/m2)과 바깥 농도에서 1 m2에 한 시간 1 g을 쓰고,
쓰는 양은 볕과 이산화탄소(50 ppm을 뺀 값)에 비례한다고 보았다. 틈새로는 공기가 한 시간에 0.5번 바뀐다.
"""
import numpy as np

from _common import diagram

FLOOR, AIR, OUTSIDE = 640.0, 1855.0, 433.0
GRAM = AIR * 1e-3 * 44.01 / (0.082057 * 288.15)        # 온실의 1 ppm이 몇 g인가(15 °C)


def morning(changes):                                  # changes(h): 한 시간에 공기가 바뀌는 횟수
    ppm, out = OUTSIDE, []
    for k in range(7 * 360, 15 * 360 + 1):
        h = k / 360
        sun = np.sin((h - 7.5) / 10 * np.pi) if 7.5 < h < 17.5 else 0.0
        use = 1.0 * FLOOR * sun * max(ppm - 50, 0) / (OUTSIDE - 50)
        ppm += (changes(h) * GRAM * (OUTSIDE - ppm) - use) / GRAM * 10 / 3600
        out.append((h, ppm))
    return np.array(out)


def draw(d):
    P = d.P
    ax = d.chart("시각", "이산화탄소(ppm)", rect=(0.075, 0.135, 0.79, 0.82), xlim=(7, 15), ylim=(150, 470),
                 xticks=range(7, 16), yticks=range(200, 451, 50))
    ax.set_xticklabels([f"{h}시" for h in range(7, 16)])
    shut, ajar = morning(lambda h: 0.5), morning(lambda h: 0.5 if h < 10 else 3.0)
    ax.axhline(OUTSIDE, color=P["dim"], lw=1.3, ls=(0, (4, 3)), zorder=1)
    ax.plot(shut[:, 0], shut[:, 1], color=P["accent"], lw=2.6, zorder=3)
    late = ajar[:, 0] >= 10
    ax.plot(ajar[late, 0], ajar[late, 1], color=P["orange"], lw=2.6, zorder=3)
    ax.plot(10, ajar[late, 1][0], "o", ms=8, color=P["orange"], zorder=4)
    ax.text(15.1, OUTSIDE, "바깥 공기", color=P["dim"], fontsize=11, va="center", clip_on=False)
    ax.text(15.1, ajar[-1, 1], "10시에 창을\n조금 연 온실", color=P["orange"], fontsize=11, va="center", clip_on=False)
    ax.text(15.1, shut[-1, 1], "창을 닫아 둔\n온실", color=P["accent"], fontsize=11, va="center", clip_on=False)
    ax.annotate("해가 들자마자 줄기 시작한다", (8.55, 404), (7.35, 318), color=P["text"], fontsize=11, ha="left", va="center",
                arrowprops=dict(arrowstyle="-|>", color=P["dim"], lw=1.4))
    ax.text(14.9, 165, "예시 자료(모형으로 셈한 값)", color=P["dim"], fontsize=10, ha="right", va="center")


diagram("22-co2-morning", draw, w=10.6, h=4.9)
