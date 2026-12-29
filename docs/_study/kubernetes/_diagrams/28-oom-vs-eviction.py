"""28장 2절: 커널이 컨테이너를 죽이면 같은 파드에서 다시 뜨고, kubelet이 축출하면 새 파드가 생긴다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def node(d, x, y, name):
    d.box(x, y, 26, 14.5, d.P["chip"])
    d.text(x + 13, y + 12.4, name, size=9.5, color=d.P["dim"])


def pod(d, x, y, label, ec=None, lw=1.4):
    d.box(x + 2, y + 1.6, 22, 8.6, d.P["blue"], ec=ec, lw=lw)
    d.text(x + 13, y + 5.9, label, size=10)


def draw(d):
    P = d.P
    d.text(50, 43.6, "컨테이너가 제 한도를 넘었다: 커널이 컨테이너를 죽인다(OOM)", size=11.5)
    node(d, 8, 26, "노드 saessak-worker")
    pod(d, 8, 26, "파드 …-59g6q\n컨테이너가 죽음", ec=P["orange"], lw=2.4)
    d.arrow(35.5, 32, 64.5, 32)
    d.text(50, 34, "같은 파드에서 다시 시작", size=9.5, color=P["dim"])
    node(d, 66, 26, "노드 saessak-worker")
    pod(d, 66, 26, "파드 …-59g6q\nRESTARTS 1", ec=P["accent"], lw=2.4)

    d.text(50, 19.6, "노드에 남은 것이 모자라다: kubelet이 파드를 내보낸다(축출)", size=11.5)
    node(d, 8, 2, "노드 saessak-worker")
    d.ax.add_patch(FancyBboxPatch((10, 3.6), 22, 8.6, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=2.0,
                                  edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
    d.text(21, 7.9, "파드 …-59g6q\n기록만 남는다", size=10)
    d.arrow(35.5, 8, 64.5, 8)
    d.text(50, 10, "디플로이먼트가 새로 만든다", size=9.5, color=P["dim"])
    node(d, 66, 2, "자리가 있는 노드")
    pod(d, 66, 2, "새 파드 …-wzwlz\nRESTARTS 0", ec=P["accent"], lw=2.4)


diagram("28-oom-vs-eviction", draw, w=11, h=5.1, ymax=46)
