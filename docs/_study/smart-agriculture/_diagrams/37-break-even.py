"""37장 3절: 한 동에 제어기를 달았을 때 한 해에 남는 돈. 셈으로 남는 돈과 통장에 남는 돈을 따로 긋는다.

한 동의 제어기와 설비 1,070만 원, 유지비 5%, 온도와 물을 돌보는 30.7시간이 절반으로, 한 시간 24,100원,
딸기 매출 2,613만 원, 늘어난 매출의 절반은 따고 부치는 데 다시 나간다. 모두 35장의 가정을 한 동으로 줄인 것이다.
"""
from _common import diagram

SALES, KEEP = 40_830_905 * 0.64, 1_070e4 * 0.05
CARE = 48.0 * 0.64 * 0.5 * 24_100


def bank(more):                                  # 통장: 늘어난 매출의 절반에서 유지비를 뺀다 [만 원]
    return (SALES * more / 100 * 0.5 - KEEP) / 1e4


def count(more):                                 # 셈: 줄어든 시간의 가격까지 더한다 [만 원]
    return bank(more) + CARE / 1e4


ZERO = {f: -f(0) / (f(1) - f(0)) for f in (count, bank)}


def draw(d):
    P = d.P
    ax = d.chart("제어기 덕에 딸기가 더 나온 몫(%)", "한 해에 남는 돈(만 원)", rect=(0.085, 0.135, 0.72, 0.83),
                 xlim=(0, 8), ylim=(-62, 94), xticks=range(0, 9), yticks=[-50, 0, 50])
    ax.axhline(0, color=P["edge"], lw=1.2, zorder=1)
    ax.axvline(5, color=P["violet"], lw=1.6, ls=(0, (5, 4)), zorder=1)
    ax.text(5.1, -47, "민지가 그은 선", fontsize=11.5, color=P["violet"], ha="left", va="center")
    for f, color, name in ((count, "accent", "셈으로 남는 돈\n(줄어든 시간까지)"), (bank, "orange", "통장에 남는 돈")):
        ax.plot([0, 8], [f(0), f(8)], color=P[color], lw=2.6, zorder=3)
        ax.plot([ZERO[f]], [0], "o", color=P[color], ms=8, zorder=4)
        ax.text(8.12, f(8), name, fontsize=12, color=P[color], ha="left", va="center", clip_on=False, linespacing=1.35)
    ax.text(ZERO[count] - 0.08, 9, f"{ZERO[count]:.1f}%", fontsize=12, color=P["accent"], ha="right", va="center")
    ax.text(ZERO[bank] + 0.12, -9, f"{ZERO[bank]:.1f}%", fontsize=12, color=P["orange"], ha="left", va="center")
    print({f.__name__: round(z, 2) for f, z in ZERO.items()}, [(m, round(count(m), 1), round(bank(m), 1)) for m in (0, 3, 5, 7.15)])


diagram("37-break-even", draw, w=9.8, h=4.7)
