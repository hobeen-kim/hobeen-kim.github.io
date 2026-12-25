"""24장 3절: 배액률과 배액의 EC. 급액 1.0, 딸기가 먹는 진하기 0.8로 놓고, 오래 이어 갔을 때 다다르는 값."""
import numpy as np

from _common import diagram

SUPPLY, EATEN = 1.0, 0.8


def drain_ec(r):
    return (SUPPLY - (1 - r) * EATEN) / r


def draw(d):
    P = d.P
    ax = d.chart("배액률(%)", "배액의 EC(dS/m)", rect=(0.085, 0.15, 0.80, 0.78),
                 xlim=(0, 52), ylim=(0, 5.6), xticks=[5, 10, 20, 30, 40, 50], yticks=[0, 1, 2, 3, 4, 5])
    r = np.linspace(0.045, 0.50, 300)
    ax.axhline(SUPPLY, color=P["dim"], lw=1.2, ls=(0, (4, 3)), zorder=1)
    ax.text(52.6, SUPPLY, "준 물 1.0", color=P["dim"], fontsize=10.5, va="center", clip_on=False)
    ax.plot(r * 100, drain_ec(r), color=P["accent"], lw=2.6, zorder=3)
    for x, dx, dy, ha in ((5, 1.4, 0.05, "left"), (10, 1.3, 0.12, "left"), (20, 0.7, 0.30, "left"), (30, 0.7, 0.28, "left")):
        y = drain_ec(x / 100)
        ax.plot([x], [y], "o", ms=8, color=P["orange"], zorder=4)
        ax.text(x + dx, y + dy, f"{y:.1f}", color=P["text"], fontsize=12, ha=ha, va="center")
    ax.annotate("덜 흘려보낼수록\n뿌리 둘레가 짜진다", (7.6, 3.55), (17, 4.35), color=P["text"], fontsize=11, ha="left", va="center",
                arrowprops=dict(arrowstyle="-|>", color=P["dim"], lw=1.4))
    ax.text(51.5, 5.35, "그 배액률을 오래 이어 갔을 때 다다르는 값(먹는 진하기 0.8)", color=P["dim"], fontsize=10, ha="right", va="center")


if __name__ == "__main__":
    diagram("24-drain-ec", draw, w=10.2, h=4.6)
