"""41장 5절: 스냅샷은 원본과 같은 저장소 안에 남고, 밖으로 옮긴 사본만 저장소를 잃어도 남는다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 5, 58, 32, P["chip"])
    d.text(30, 33.7, "저장소 하나, 계정 하나", size=10.5, color=P["dim"])
    d.ax.add_patch(FancyBboxPatch((3.5, 8), 53, 22.5, boxstyle="round,pad=0.02,rounding_size=0.8", linewidth=1.8,
                                  edgecolor=P["orange"], facecolor="none", linestyle=(0, (5, 3))))
    d.text(30, 10.6, "저장소를 잃거나 네임스페이스를 지우면 함께 사라진다", size=9.4, color=P["orange"])
    d.box(6, 15, 19, 12, P["brown"])
    d.text(15.5, 21, "디스크\n(db-lab)", size=10)
    d.box(35, 15, 19, 12, P["brown"])
    d.text(44.5, 21, "스냅샷\n(before-cleanup)", size=10)
    d.arrow(25.5, 21, 34.5, 21)
    d.text(30, 23.3, "찍는다", size=9.2, color=P["dim"])

    d.box(77, 5, 22, 32, P["chip"])
    d.text(88, 33.7, "다른 지역, 다른 계정", size=10.5, color=P["dim"])
    d.box(79.5, 15, 17, 12, P["green"], ec=P["accent"], lw=2)
    d.text(88, 21, "백업", size=10.5)
    d.arrow(54.5, 21, 79, 21)
    d.text(67.8, 23.3, "옮긴다", size=9.2, color=P["dim"])


diagram("41-same-place", draw, w=11, h=4.1, ymax=39)
