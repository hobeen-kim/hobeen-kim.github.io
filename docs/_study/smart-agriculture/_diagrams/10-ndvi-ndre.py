"""10장 4절: 잎의 넓이는 그대로 두고 엽록소만 늘렸을 때의 NDVI와 NDRE.

잎과 군락의 모형 PROSPECT-D와 SAIL(prosail 2.0.5). 잎 넓이 지수 5, 마른 흙.
"""
from _common import diagram

CHL = [20, 30, 40, 50, 60]
NDVI = [0.897, 0.925, 0.935, 0.939, 0.941]
NDRE = [0.546, 0.643, 0.708, 0.755, 0.790]


def draw(d):
    P = d.P
    ax = d.chart("잎의 엽록소(㎍/㎠)", "지수의 값", rect=(0.085, 0.15, 0.80, 0.80), xlim=(18, 61), ylim=(0.45, 1.0),
                 xticks=CHL, yticks=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    for y, color, name in ((NDVI, "accent", "NDVI"), (NDRE, "orange", "NDRE")):
        ax.plot(CHL, y, color=P[color], lw=2.4, marker="o", ms=5, zorder=3)
        ax.text(61.2, y[-1], name, color=P[color], fontsize=12, ha="left", va="center", clip_on=False)
        for x, v in ((CHL[0], y[0]), (CHL[1], y[1]), (CHL[-1], y[-1])):
            ax.text(x, v - 0.032, f"{v:.2f}", color=P["text"], fontsize=10.5, ha="center", va="center")
    ax.text(60.5, 0.475, "모형으로 셈한 값", color=P["dim"], fontsize=10, ha="right", va="center")


diagram("10-ndvi-ndre", draw, w=9.6, h=4.6)
