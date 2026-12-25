"""34장 3절: 열 회사를 둘씩 모두 이은 45줄과, 가운데 하나를 두고 이은 10줄."""
import numpy as np

from _common import diagram, plt

N = 10
ANGLE = np.pi / 2 + 2 * np.pi * np.arange(N) / N
SPOT = np.c_[np.cos(ANGLE), np.sin(ANGLE)]


def draw(d):
    P = d.P
    for left, hub, title in ((0.03, False, "둘씩 모두 이으면 45줄"), (0.52, True, "가운데 하나를 두면 10줄")):
        ax = d.fig.add_axes((left, 0.02, 0.45, 0.86))
        ax.set_aspect("equal")
        ax.set_xlim(-1.35, 1.35)
        ax.set_ylim(-1.2, 1.2)
        ax.axis("off")
        if hub:
            for x, y in SPOT:
                ax.plot([0, x], [0, y], color=P["accent"], lw=2.2, zorder=1)
            ax.add_patch(plt.Circle((0, 0), 0.24, facecolor=P["purple"], edgecolor=P["edge"], lw=1.4, zorder=3))
            ax.text(0, 0, "가운데", fontsize=11.5, color=P["text"], ha="center", va="center", zorder=4)
        else:
            for i in range(N):
                for j in range(i + 1, N):
                    ax.plot(*zip(SPOT[i], SPOT[j]), color=P["orange"], lw=1.1, alpha=0.85, zorder=1)
        for x, y in SPOT:
            ax.add_patch(plt.Circle((x, y), 0.115, facecolor=P["blue"], edgecolor=P["edge"], lw=1.4, zorder=3))
        d.text(27 if hub is False else 74.8, 46.6, title, size=12.5)
    d.text(50, 25, "동그라미\n하나가\n회사 하나", size=10.5, color=P["dim"])


if __name__ == "__main__":
    print("줄의 수:", N * (N - 1) // 2, N)
    diagram("34-mesh-vs-hub", draw, w=10, h=4.6)
