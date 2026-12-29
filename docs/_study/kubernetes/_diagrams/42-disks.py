"""42장 3절: 노드가 죽으면 로컬 디스크는 레플리카에서 다시 베끼고, 네트워크 디스크는 떼어서 옮겨 붙인다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def dead(d, x, y, w, h, label):
    P = d.P
    d.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.6,
                                  edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
    d.text(x + w / 2, y + h / 2, label, size=9.4, color=P["orange"])


def draw(d):
    P = d.P
    d.text(24, 45.5, "로컬 디스크", size=11.5)
    dead(d, 1, 8, 13, 31, "죽은 노드\n\n파드와\n디스크를\n함께 잃음")
    for x, pod, disk in ((18, "레플리카", "디스크"), (35, "새 레플리카", "빈 디스크")):
        d.box(x, 8, 13, 31, P["chip"])
        d.text(x + 6.5, 36, "노드", size=9.4, color=P["dim"])
        d.box(x + 1, 23, 11, 9, P["blue"])
        d.text(x + 6.5, 27.5, pod, size=9.4)
        d.box(x + 1, 11, 11, 8, P["brown"])
        d.text(x + 6.5, 15, disk, size=9.4)
    d.arrow(30.4, 15, 35.6, 15)
    d.text(33, 4.5, "통째로 다시 베낀다", size=9.4, color=P["dim"])

    d.text(76.5, 45.5, "네트워크 디스크", size=11.5)
    dead(d, 55, 22, 18, 17, "죽은 노드")
    d.box(80, 22, 18, 17, P["chip"])
    d.text(89, 36, "노드", size=9.4, color=P["dim"])
    d.box(82, 24.5, 14, 9, P["blue"])
    d.text(89, 29, "새 파드", size=9.4)
    d.box(66, 3, 21, 9, P["brown"])
    d.text(76.5, 7.5, "노드 밖의 디스크", size=9.4)
    d.arrow(64, 21.6, 72, 12.4, color=P["orange"], ls="--")
    d.arrow(89, 21.6, 81, 12.4)
    d.text(63.5, 16, "뗀다", size=9.4, color=P["dim"])
    d.text(90.5, 16, "다시 붙인다", size=9.4, color=P["dim"])


diagram("42-disks", draw, w=11.5, h=4.6, ymax=48)
