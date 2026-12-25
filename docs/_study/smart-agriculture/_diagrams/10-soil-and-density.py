"""10장 3절: 잎이 우거질수록 NDVI가 어떻게 오르나. 마른 흙과 젖은 흙 위에서 따로 셈했다.

잎과 군락의 모형 PROSPECT-D와 SAIL(prosail 2.0.5). 엽록소 45 ug/cm2, 해의 높이 60도, 바로 위에서 본 값에 가깝다.
"""
from _common import diagram

LAI = [0, 0.25, 0.5, 1, 2, 3, 4, 5, 6, 8]
DRY = [0.115, 0.241, 0.357, 0.554, 0.794, 0.891, 0.925, 0.937, 0.941, 0.943]
WET = [0.269, 0.504, 0.644, 0.790, 0.891, 0.921, 0.933, 0.938, 0.940, 0.942]


def draw(d):
    P = d.P
    ax = d.chart("잎 넓이 지수(땅 1 ㎡ 위에 있는 잎의 넓이, ㎡)", "NDVI", rect=(0.075, 0.14, 0.90, 0.81), xlim=(0, 8.15), ylim=(0, 1.04),
                 xticks=range(0, 9), yticks=[0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.plot(LAI, WET, color=P["accent"], lw=2.4, marker="o", ms=4.5, zorder=3)
    ax.plot(LAI, DRY, color=P["orange"], lw=2.4, marker="o", ms=4.5, zorder=3)
    ax.plot([0.5, 0.5], [0.357, 0.644], color=P["dim"], lw=1.4, ls=(0, (3, 2)), zorder=2)
    ax.text(0.40, 0.675, "0.64", color=P["accent"], fontsize=11.5, ha="right", va="center")
    ax.text(0.62, 0.335, "0.36", color=P["orange"], fontsize=11.5, ha="left", va="center")
    ax.text(1.02, 0.86, "젖은 흙 위", color=P["accent"], fontsize=11.5, ha="center", va="center")
    ax.text(1.72, 0.62, "마른 흙 위", color=P["orange"], fontsize=11.5, ha="left", va="center")
    ax.annotate("잎이 세 겹을 넘으면 거의 오르지 않는다", (5.0, 0.925), (5.0, 0.73), color=P["text"], fontsize=11, ha="center", va="center",
                arrowprops=dict(arrowstyle="-|>", color=P["dim"], lw=1.4))
    ax.text(8.1, 0.04, "모형으로 셈한 값", color=P["dim"], fontsize=10, ha="right", va="center")


diagram("10-soil-and-density", draw, w=11, h=4.9)
