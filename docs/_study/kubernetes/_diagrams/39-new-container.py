"""39장 1절과 2절: 컨테이너가 죽으면 쓰기 계층째 버리고 새로 만들지만, 파드에 딸린 폴더는 그대로 이어진다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def draw(d):
    P = d.P
    d.box(4, 2, 92, 41, P["chip"])
    d.text(50, 40.3, "파드 farm-photo-…-slj55 (이름과 주소는 그대로)", size=11)

    d.ax.add_patch(FancyBboxPatch((9, 17.5), 32, 19, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.8,
                                  edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
    d.text(25, 33.6, "첫 컨테이너 (끝남)", size=10.5, color=P["orange"])
    d.box(12, 20, 26, 9.5, P["bg"], ec=P["orange"])
    d.text(25, 24.7, "쓰기 계층\n/tmp/photos/apdeul.txt", size=9.5, color=P["orange"])

    d.box(59, 17.5, 32, 19, P["blue"], ec=P["accent"], lw=2.2)
    d.text(75, 33.6, "새 컨테이너 (RESTARTS 1)", size=10.5)
    d.box(62, 20, 26, 9.5, P["bg"])
    d.text(75, 24.7, "쓰기 계층\n(비어 있음)", size=9.5)

    d.arrow(42.5, 28, 57.5, 28)
    d.text(50, 30.4, "kubelet이 새로 만든다", size=9.5, color=P["dim"])

    d.box(25, 4.5, 50, 7, P["brown"])
    d.text(50, 8, "emptyDir: /photos/apdeul.txt", size=10.5)
    d.arrow(25, 17, 33, 12.2, color=P["orange"], style="<|-|>")
    d.arrow(75, 17, 67, 12.2, style="<|-|>")


diagram("39-new-container", draw, w=10.5, h=4.7, ymax=45)
