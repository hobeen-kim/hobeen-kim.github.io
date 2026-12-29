"""17장 1절: 컨테이너를 따로 놓으면 다른 노드로 갈 수 있고, 파드로 묶으면 한 노드에서 폴더를 함께 쓴다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def folder(d, x, y, w, label, empty=False):
    P = d.P
    if empty:
        d.ax.add_patch(FancyBboxPatch((x, y), w, 6.5, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.8,
                                      edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
    else:
        d.box(x, y, w, 6.5, P["brown"])
    d.text(x + w / 2, y + 3.2, label, size=9.5, color=P["orange"] if empty else None)


def container(d, x, y, w, name, what):
    d.box(x, y, w, 8, d.P["bg"])
    d.text(x + w / 2, y + 4, f"{name}\n{what}", size=9.5)


def draw(d):
    P = d.P
    d.text(24.5, 40.3, "컨테이너를 하나씩 놓으면", size=11.5)
    d.box(1.5, 1.5, 22, 35, P["chip"])
    d.text(12.5, 33.4, "saessak-worker", size=10)
    container(d, 4, 19.5, 17, "web", "화면을 내준다")
    folder(d, 4, 5, 17, "빈 폴더", empty=True)
    d.arrow(12.5, 19.1, 12.5, 12, color=P["orange"], ls="--")
    d.text(17.4, 15.4, "파일이\n없다", size=9.5, color=P["orange"])

    d.box(25.5, 1.5, 22, 35, P["chip"])
    d.text(36.5, 33.4, "saessak-worker2", size=10)
    container(d, 28, 19.5, 17, "notice", "알림을 적는다")
    folder(d, 28, 5, 17, "index.html")
    d.arrow(36.5, 19.1, 36.5, 12)

    d.text(75.5, 40.3, "파드로 묶어 놓으면", size=11.5)
    d.box(52.5, 1.5, 46, 35, P["chip"])
    d.text(75.5, 33.4, "saessak-worker2", size=10)
    d.box(55, 3.5, 41, 27, P["blue"])
    d.text(75.5, 27.9, "파드 farm-web", size=10)
    container(d, 57, 17, 17, "web", "화면을 내준다")
    container(d, 77, 17, 17, "notice", "알림을 적는다")
    folder(d, 67, 5, 17, "index.html")
    d.arrow(85.5, 16.6, 80, 12)
    d.arrow(71, 12, 65.5, 16.6)


diagram("17-why-pod", draw, w=11, h=4.7, ymax=42.7)
