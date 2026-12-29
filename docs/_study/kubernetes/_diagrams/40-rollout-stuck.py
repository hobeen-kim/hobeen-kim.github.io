"""40장 3절: 디스크를 쥔 옛 파드와 디스크를 기다리는 새 파드가 서로를 기다린다. Recreate는 옛 파드부터 끝낸다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def draw(d):
    P = d.P
    d.text(25, 36.5, "롤링 업데이트: 서로를 기다린다", size=11.5)
    d.box(3, 20, 18, 9, P["blue"], ec=P["accent"], lw=2.2)
    d.text(12, 24.5, "옛 파드 1.0\nRunning", size=10)
    d.ax.add_patch(FancyBboxPatch((29, 20), 18, 9, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.8,
                                  edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
    d.text(38, 24.5, "새 파드 2.0\nPending", size=10, color=P["orange"])
    d.box(14, 3, 22, 7, P["brown"])
    d.text(25, 6.5, "디스크 photos (RWOP)", size=10)
    d.arrow(12, 19.6, 20, 10.6)
    d.text(7.5, 14.8, "쥐고 있다", size=9.5)
    d.arrow(38, 19.6, 30, 10.6, color=P["orange"], ls="--")
    d.text(43.5, 14.8, "놓기를 기다린다", size=9.5, color=P["orange"])
    d.arrow(14, 29.4, 36, 29.4, color=P["orange"], ls="--", rad=-0.18)
    d.text(25, 32.8, "새 파드가 준비돼야 끝낸다", size=9.5, color=P["orange"])

    d.ax.plot([51.5, 51.5], [2, 37.5], color=P["edge"], lw=1.0, ls=":")

    d.text(76, 36.5, "Recreate: 하나씩 차례로", size=11.5)
    d.ax.add_patch(FancyBboxPatch((55, 20), 18, 9, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.4,
                                  edgecolor=P["edge"], facecolor=P["bg"], linestyle=(0, (4, 3))))
    d.text(64, 24.5, "옛 파드 1.0\n(먼저 끝낸다)", size=10, color=P["dim"])
    d.box(80, 20, 18, 9, P["blue"], ec=P["accent"], lw=2.2)
    d.text(89, 24.5, "새 파드 2.0\nRunning", size=10)
    d.arrow(73.6, 24.5, 79.4, 24.5)
    d.box(65, 3, 22, 7, P["brown"])
    d.text(76, 6.5, "디스크 photos (RWOP)", size=10)
    d.arrow(89, 19.6, 81, 10.6)
    d.text(93, 14.8, "이어받는다", size=9.5)


diagram("40-rollout-stuck", draw, w=11.5, h=4.4, ymax=39)
