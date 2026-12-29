"""23장 2절과 4절: 디플로이먼트의 새 파드는 이름도 디스크도 새것이고, 스테이트풀셋의 새 파드는 같은 이름으로 같은 디스크를 찾아간다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def pod(d, x, y, name, gone=False):
    P = d.P
    if gone:
        d.ax.add_patch(FancyBboxPatch((x, y), 18, 7, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.6,
                                      edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
        d.text(x + 9, y + 3.5, f"{name}\n(지워짐)", size=9.5, color=P["orange"])
        return
    d.box(x, y, 18, 7, P["blue"], ec=P["accent"], lw=2.2)
    d.text(x + 9, y + 3.5, f"{name}\n(새 파드)", size=9.5)


def disk(d, x, y, w, label, gone=False):
    P = d.P
    if gone:
        d.ax.add_patch(FancyBboxPatch((x, y), w, 7, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.6,
                                      edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
        d.text(x + w / 2, y + 3.5, label, size=9.5, color=P["orange"])
        return
    d.box(x, y, w, 7, P["brown"])
    d.text(x + w / 2, y + 3.5, label, size=9.5)


def draw(d):
    P = d.P
    d.text(24, 30.5, "디플로이먼트", size=11.5)
    pod(d, 2, 18, "farm-db-…-5gm7s", gone=True)
    pod(d, 28, 18, "farm-db-…-9cz7v")
    d.arrow(20.6, 21.5, 27.4, 21.5, color=P["dim"])
    disk(d, 2, 3, 18, "기록이 든 파일\n(함께 사라짐)", gone=True)
    disk(d, 28, 3, 18, "빈 데이터베이스")
    d.arrow(11, 17.6, 11, 10.4, color=P["orange"])
    d.arrow(37, 17.6, 37, 10.4)

    d.text(76, 30.5, "디스크를 붙인 스테이트풀셋", size=11.5)
    pod(d, 54, 18, "farm-db-0", gone=True)
    pod(d, 80, 18, "farm-db-0")
    d.arrow(72.6, 21.5, 79.4, 21.5, color=P["dim"])
    disk(d, 62, 3, 28, "data-farm-db-0\n(기록이 든 디스크)")
    d.arrow(63, 17.6, 69, 10.4, color=P["orange"])
    d.arrow(89, 17.6, 83, 10.4)


diagram("23-name-and-disk", draw, w=11, h=3.8, ymax=33.5)
