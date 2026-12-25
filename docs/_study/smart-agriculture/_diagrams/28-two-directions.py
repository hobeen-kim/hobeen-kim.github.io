"""28장 3절: 100 m x 40 m 논을 긴 쪽과 짧은 쪽으로 갈 때의 줄과 걸리는 시간."""
import math

import numpy as np

from _common import diagram, plt

W, V, TURN = 2.4, 3.5 / 3.6, 20.0             # 작업 폭 [m], 시속 3.5 km [m/s], 한 번 도는 시간 [s]
LONG, WIDE = 100.0, 40.0
K = 0.455                                     # 1 m가 차지하는 칸
MIN = 1.02                                    # 막대에서 1분이 차지하는 칸


def draw(d):
    P, ax = d.P, d.ax

    def field(x0, y0, along_long):
        run, span = (LONG, WIDE) if along_long else (WIDE, LONG)
        n = math.ceil(span / W)
        gap = span / n
        ax.add_patch(plt.Rectangle((x0, y0), LONG * K, WIDE * K, facecolor=P["green"], edgecolor=P["edge"], lw=1.4, zorder=1))

        def put(u, v):                        # u는 가는 쪽, v는 줄이 늘어서는 쪽
            u, v = np.asarray(u), np.asarray(v)
            return (x0 + u * K, y0 + v * K) if along_long else (x0 + v * K, y0 + u * K)

        a = np.linspace(-np.pi / 2, np.pi / 2, 16)
        for i in range(n):
            v = (i + 0.5) * gap
            ax.plot(*put([2.2, run - 2.2], [v, v]), color=P["accent"], lw=1.5, zorder=3, solid_capstyle="butt")
            if i < n - 1:
                side = 1 if i % 2 == 0 else -1
                u = (run - 2.2 if side == 1 else 2.2) + side * gap / 2 * 0.95 * np.cos(a)
                ax.plot(*put(u, v + gap / 2 + gap / 2 * np.sin(a)), color=P["orange"], lw=2.2, zorder=4)
        drive, turn = n * run / V / 60, (n - 1) * TURN / 60
        yb = y0 - 6.4
        ax.add_patch(plt.Rectangle((x0, yb), drive * MIN, 3.0, facecolor=P["accent"], edgecolor="none", zorder=3))
        ax.add_patch(plt.Rectangle((x0 + drive * MIN + 0.3, yb), turn * MIN, 3.0, facecolor=P["orange"], edgecolor="none", zorder=3))
        d.text(x0 + drive * MIN / 2, yb - 2.2, f"달리기 {drive:.1f}분", size=11)
        d.text(x0 + drive * MIN + max(turn * MIN / 2, 3.6), yb - 2.2, f"돌기 {turn:.1f}분", size=11)
        title = "긴 쪽으로" if along_long else "짧은 쪽으로"
        d.text(x0 + LONG * K / 2, y0 + WIDE * K + 2.6, f"{title}: {n}줄, {n - 1}번 돌기, {drive + turn:.0f}분", size=12.5, weight="bold")

    field(2.5, 11.5, True)
    field(52.0, 11.5, False)


diagram("28-two-directions", draw, w=12, h=4.2, xmax=100, ymax=35)
