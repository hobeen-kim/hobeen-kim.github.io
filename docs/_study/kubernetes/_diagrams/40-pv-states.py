"""40장 4절: PVC를 지운 뒤 PV가 가는 길은 reclaimPolicy에 따라 갈린다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def draw(d):
    P = d.P
    d.box(4, 14, 20, 9, P["brown"], ec=P["accent"], lw=2.2)
    d.text(14, 18.5, "Bound\nPVC와 묶여 있다", size=10)
    d.ax.add_patch(FancyBboxPatch((60, 26), 32, 9, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.8,
                                  edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
    d.text(76, 30.5, "PV도 디스크도 사라진다", size=10.5, color=P["orange"])
    d.box(44, 9, 20, 9, P["brown"])
    d.text(54, 13.5, "Released\n디스크는 남았다", size=10)
    d.box(77, 9, 20, 9, P["brown"])
    d.text(87, 13.5, "Available\n묶일 수 있다", size=10)

    d.path([(14, 23.6), (14, 30.5), (59.4, 30.5)], color=P["orange"])
    d.text(37, 32.6, "PVC를 지운다 (Delete)", size=9.5, color=P["orange"])
    d.arrow(24.6, 17, 43.4, 14.2)
    d.text(34, 19.2, "PVC를 지운다\n(Retain)", size=9.5)
    d.arrow(64.6, 13.5, 76.4, 13.5)
    d.text(70.5, 20.6, "사람이\nclaimRef를\n고친다", size=9.5)
    d.path([(87, 8.4), (87, 3), (14, 3), (14, 13.4)])
    d.text(50, 5, "PVC를 다시 넣으면 묶인다", size=9.5)


diagram("40-pv-states", draw, w=11, h=4.2, ymax=37)
