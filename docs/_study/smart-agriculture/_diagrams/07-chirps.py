"""7장 2절: 같은 32.8 ms 동안 SF7은 기호 32개를, SF12는 하나를 말한다(대역폭 125 kHz)."""
import numpy as np

from _common import diagram

SPAN = 2 ** 12 / 125                          # SF12 기호 하나의 길이 [ms]
STARTS = np.random.default_rng(3).integers(22, 106, 32)      # 기호 32개가 저마다 출발하는 자리


def sweep(ax, t0, length, start, color, lw):
    """start(0~1)에서 출발해 끝까지 올라간 뒤 맨 아래로 돌아와 이어 오른다."""
    turn = t0 + (1 - start) * length
    ax.plot([t0, turn], [start, 1], color=color, lw=lw, solid_capstyle="round")
    if start > 0:
        ax.plot([turn, t0 + length], [0, start], color=color, lw=lw, solid_capstyle="round")


def draw(d):
    P = d.P
    top = d.chart("", "", rect=(0.15, 0.575, 0.82, 0.33), xlim=(-0.3, SPAN + 0.3), ylim=(-0.08, 1.08), xticks=[], yticks=[])
    low = d.chart("시간(ms)", "", rect=(0.15, 0.155, 0.82, 0.33), xlim=(-0.3, SPAN + 0.3), ylim=(-0.08, 1.08),
                  xticks=[0, 5, 10, 15, 20, 25, 30], yticks=[])
    step = 2 ** 7 / 125
    for i, s in enumerate(STARTS):
        sweep(top, i * step, step, s / 128, P["orange"], 1.7)
    sweep(low, 0, SPAN, 0.3, P["accent"], 2.8)
    for ax, name, note, color in ((top, "SF7", "기호 32개", "orange"), (low, "SF12", "기호 1개", "accent")):
        ax.text(-0.02, 0.66, name, transform=ax.transAxes, fontsize=15, color=P[color], ha="right", va="center", fontweight="bold")
        ax.text(-0.02, 0.36, note, transform=ax.transAxes, fontsize=11.5, color=P["text"], ha="right", va="center")
        ax.annotate("", (0.012, 1.06), (0.012, -0.02), xycoords="axes fraction", textcoords="axes fraction",
                    arrowprops=dict(arrowstyle="-|>", color=P["dim"], lw=1.3))
    top.text(0.0, 1.15, "높은 주파수", transform=top.transAxes, fontsize=10, color=P["dim"], ha="left", va="center")


diagram("07-chirps", draw, w=10.5, h=4.6)
