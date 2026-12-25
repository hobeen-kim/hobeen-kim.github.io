"""33장 5절: 평년값이 해마다 빗나간 크기(실제 - 평년값). 열다섯 해 가운데 열둘이 28 kg 안에 든다."""
import numpy as np

from _common import diagram

RICE = [466, 520, 534, 483, 496, 473, 508, 520, 542, 539, 527, 524, 513, 483, 530, 518, 523, 514, 522, 524]
YEAR = list(range(2012, 2027))
MISS = [RICE[y - 2007] - float(np.sort(RICE[y - 2012:y - 2007])[1:4].mean()) for y in YEAR]
BAND = 28


def draw(d):
    P = d.P
    ax = d.chart("", "실제 - 평년값(kg/10a)", rect=(0.09, 0.09, 0.80, 0.88), xlim=(2011.3, 2026.7), ylim=(-58, 58),
                 xticks=YEAR, yticks=[-40, -20, 0, 20, 40])
    ax.axhspan(-BAND, BAND, color=P["purple"], alpha=0.75, lw=0, zorder=0)
    ax.axhline(0, color=P["edge"], lw=1.2, zorder=2)
    for y, m in zip(YEAR, MISS):
        out = abs(m) > BAND
        ax.bar(y, m, 0.62, color=P["orange" if out else "accent"], zorder=3)
        if out:
            ax.text(y, m + (2.5 if m > 0 else -2.5), f"{m:+.0f}", color=P["text"], fontsize=12, ha="center", va="bottom" if m > 0 else "top")
    ax.text(2026.95, BAND, "+28", color=P["text"], fontsize=12, ha="left", va="center", clip_on=False)
    ax.text(2026.95, -BAND, "-28", color=P["text"], fontsize=12, ha="left", va="center", clip_on=False)


if __name__ == "__main__":
    print({y: round(m, 1) for y, m in zip(YEAR, MISS)}, sum(abs(m) <= BAND for m in MISS), "해가 띠 안")
    diagram("33-misses", draw, w=10.4, h=4.5)
