"""39장 3절: 같은 매니페스트라도 파드가 다른 노드로 가면 그 노드의 폴더를 보게 된다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def draw(d):
    P = d.P
    for x, name in ((3, "saessak-worker"), (56, "saessak-worker2")):
        d.box(x, 2, 41, 34, P["chip"])
        d.text(x + 20.5, 33, f"노드 {name}", size=10.5, color=P["dim"])

    d.ax.add_patch(FancyBboxPatch((10, 19), 27, 9.5, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.8,
                                  edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
    d.text(23.5, 23.7, "farm-photo\n(지워짐)", size=10, color=P["orange"])
    d.box(63, 19, 27, 9.5, P["blue"], ec=P["accent"], lw=2.2)
    d.text(76.5, 23.7, "farm-photo\n(새 파드)", size=10)

    d.box(10, 4.5, 27, 8, P["brown"])
    d.text(23.5, 8.5, "/srv\napdeul.txt", size=10)
    d.box(63, 4.5, 27, 8, P["brown"])
    d.text(76.5, 8.5, "/srv\n(비어 있음)", size=10)

    d.arrow(23.5, 18.6, 23.5, 13, color=P["orange"])
    d.arrow(76.5, 18.6, 76.5, 13)
    d.arrow(38, 23.7, 62, 23.7, color=P["dim"])


diagram("39-host-path", draw, w=10, h=4, ymax=38)
