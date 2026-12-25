"""22장 2절: 온도와 습도로 읽는 포차의 지도. 공책의 네 줄을 얹는다.

포화 수증기압은 FAO 관개배수 논문 56의 식이다. 띠의 경계는 0.3과 1.5 kPa(Shamshiri 등 2018, 토마토),
0.8과 1.2 kPa(Yamanaka 등 2025가 인용한 딸기의 알맞은 폭)이다.
"""
import numpy as np

from _common import diagram

NOTES = [("오전 6시", 8, 95, (8.9, 92.6), "left"), ("오전 11시", 20, 60, (19.1, 57.2), "right"),
         ("오후 1시", 28, 60, (28.9, 57.4), "left"), ("오후 5시", 14, 80, (14.9, 78.2), "left")]


def es(t):
    return 0.6108 * np.exp(17.27 * t / (t + 237.3))


def draw(d):
    P = d.P
    ax = d.chart("온도(°C)", "상대습도(%)", rect=(0.075, 0.125, 0.80, 0.85), xlim=(5, 35), ylim=(35, 100),
                 xticks=range(5, 36, 5), yticks=range(40, 101, 10))
    t = np.linspace(5, 35, 300)
    line = {v: 100 * (1 - v / es(t)) for v in (0.3, 0.8, 1.2, 1.5)}     # 포차가 v가 되는 습도
    ax.fill_between(t, line[0.3], 100, color=P["blue"], lw=0, zorder=1)
    ax.fill_between(t, line[1.2], line[0.8], color=P["green"], lw=0, zorder=1)
    ax.fill_between(t, 35, np.maximum(line[1.5], 35), color=P["brown"], lw=0, zorder=1)
    for v, rh in line.items():
        ax.plot(t, rh, color=P["edge"], lw=1.3, zorder=2)
        ax.text(35.4, rh[-1], f"{v:.1f} kPa", color=P["dim"], fontsize=10.5, va="center", clip_on=False)
    ax.text(26.5, 95.6, "젖는 쪽: 물방울과 곰팡이", color=P["text"], fontsize=11.5, ha="center", va="center")
    ax.text(25.2, 69.0, "딸기에 알맞은 띠", color=P["text"], fontsize=11.5, ha="center", va="center", rotation=17)
    ax.text(30.4, 45.0, "시드는 쪽", color=P["text"], fontsize=11.5, ha="center", va="center")
    ax.plot([20, 28], [60, 60], color=P["orange"], lw=1.8, ls=(0, (4, 3)), zorder=4)
    for name, x, y, (tx, ty), ha in NOTES:
        ax.plot(x, y, "o", ms=9, color=P["orange"], mec=P["bg"], mew=1.4, zorder=5)
        ax.text(tx, ty, name, color=P["text"], fontsize=11.5, ha=ha, va="center", weight="bold", zorder=6)


diagram("22-vpd-map", draw, w=10.2, h=5.8)
