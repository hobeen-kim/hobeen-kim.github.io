"""13장 2절: 시계가 틀리면 세 원이 한 점에서 만나지 않고, 모두 같은 길이만큼 줄이면 만난다(높이를 뺀 납작한 그림)."""
import numpy as np

from _common import diagram, plt

SATS = [(-17, 26), (2, 32), (20, 22)]     # 휴대폰(0, 0)에서 본 위성의 자리
EXTRA = 6.4                               # 시계가 앞서 가서 모든 거리에 똑같이 더해진 길이
BASE = 14.5                               # 휴대폰의 높이


def draw(d):
    P, ax = d.P, d.ax

    def panel(cx, extra, color, title):
        for i, (sx, sy) in enumerate(SATS):
            r = np.hypot(sx, sy) + extra
            mid = np.arctan2(-sy, -sx)
            t = np.linspace(mid - 0.4, mid + 0.4, 80)
            ax.plot(cx + sx + r * np.cos(t), BASE + sy + r * np.sin(t), color=P[color], lw=2.3, zorder=3)
            ax.plot([cx + sx, cx + sx + r * np.cos(mid)], [BASE + sy, BASE + sy + r * np.sin(mid)],
                    color=P["edge"], lw=1.0, ls=(0, (4, 3)), zorder=2)
            ax.add_patch(plt.Rectangle((cx + sx - 2.9, BASE + sy - 1.4), 5.8, 2.8, facecolor=P["gray"], edgecolor=P["edge"], lw=1.3, zorder=5))
            ax.text(cx + sx, BASE + sy, f"위성 {i + 1}", fontsize=10.5, color=P["text"], ha="center", va="center", zorder=6)
        ax.plot([cx], [BASE], marker="o", ms=10, color=P["text"], zorder=7)
        d.text(cx, 51.4, title, size=13, weight="bold")

    panel(25, EXTRA, "orange", "잰 거리 그대로")
    panel(75, 0, "accent", "셋을 똑같이 줄이면")
    d.text(27.6, BASE + 1.6, "휴대폰", size=11, ha="left")
    d.text(75, BASE - 3.6, "휴대폰", size=11)
    ax.plot([50, 50], [3, 49], color=P["edge"], lw=1.0, ls=":", zorder=1)


diagram("13-clock-circles", draw, w=11.2, h=5.9, ymax=54)
